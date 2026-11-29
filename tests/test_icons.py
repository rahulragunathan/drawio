"""Tests for the icon catalog itself.

These are pure-data checks against the committed name list, so they need no
draw.io install and catch a typo'd catalog entry on any machine. They guard
two silent-failure modes in particular: an extractor that looks like it
worked (thousands of names) while missing an entire source.
"""

import sys
from pathlib import Path


REPO_ROOT = Path(__file__).parent.parent
SKILL_ROOT = REPO_ROOT / "skills" / "create-diagram"
sys.path.insert(0, str(SKILL_ROOT / "scripts"))

import list_icons  # noqa: E402


def test_every_catalog_entry_resolves_to_a_real_name():
    universe = list_icons.load_names()
    catalog = list_icons.load_catalog()
    assert catalog, "no catalog parsed from references/icons.md"

    unresolved = [
        (key, name)
        for key, entry in catalog.items()
        for name in list_icons.qualified_names(key, entry)
        if name not in universe
    ]

    assert unresolved == []


def test_committed_names_include_the_javascript_wrapper_shapes():
    # These are registered in draw.io's JS and appear in no stencil file. If
    # the JS sweep regresses, extraction still yields ~9k plausible names and
    # nothing looks broken — but every AWS and Kubernetes icon starts warning.
    universe = list_icons.load_names()

    for wrapper in ("mxgraph.aws4.resourceIcon", "mxgraph.kubernetes.icon2"):
        assert wrapper in universe


def test_committed_names_include_bundled_image_paths():
    # Image assets live under drawio/src/main/webapp/ inside the archive but
    # are referenced style-relative. Filtering on the style-relative prefix
    # matches nothing, which would silently drop every Azure icon.
    universe = list_icons.load_names()

    azure = [n for n in universe if n.startswith("img/lib/azure2/")]
    assert len(azure) > 100


def test_catalog_keys_use_a_known_family_prefix():
    for key, entry in list_icons.load_catalog().items():
        assert entry["family"] in list_icons.FAMILIES, key
        assert key.startswith(entry["family"] + "-"), key


def load_template_helpers():
    """Exec the template's helper section, stopping at the diagram marker.

    build_template.py is meant to be copied, not imported — it writes a file
    when run — so the helpers are loaded by executing only the part above
    "YOUR DIAGRAM GOES HERE". That keeps these tests on the real template
    code rather than a re-vendored copy that could drift from it.
    """
    src = (SKILL_ROOT / "assets" / "build_template.py").read_text()
    head = src.split("# === YOUR DIAGRAM GOES HERE ===")[0]
    ns: dict = {}
    exec(compile(head, "build_template.py", "exec"), ns)  # noqa: S102
    return ns


def test_icon_style_renders_an_aws_tile_through_its_wrapper():
    style = load_template_helpers()["icon_style"]("aws:lambda", fill="#ED7100")

    assert "shape=mxgraph.aws4.resourceIcon;" in style
    assert "resIcon=mxgraph.aws4.lambda;" in style
    assert "fillColor=#ED7100;" in style
    # Never dashed + top-aligned together: that pair is the validator's
    # container signature and would reclassify the icon as a zone.
    assert not ("dashed=1;" in style and "verticalAlign=top;" in style)


def test_icon_style_uses_a_bare_pricon_for_kubernetes():
    style = load_template_helpers()["icon_style"]("k8s:pod")

    assert "shape=mxgraph.kubernetes.icon2;" in style
    assert "prIcon=pod;" in style


def test_icon_style_emits_an_image_shape_for_azure():
    style = load_template_helpers()["icon_style"]("azure:compute/Function_Apps.svg")

    # Must be "shape=image", never a bare "image;" token: parse_style drops
    # tokens without "=", so the bare form loses the shape marker entirely.
    assert "shape=image;" in style
    assert "image=img/lib/azure2/compute/Function_Apps.svg;" in style


def test_svg_icon_embeds_base64_with_no_semicolon_in_the_payload(tmp_path):
    helpers = load_template_helpers()
    svg = tmp_path / "logo.svg"
    svg.write_text('<svg xmlns="http://www.w3.org/2000/svg"><rect/></svg>')

    style = helpers["icon_style"](helpers["svg_icon"](svg))

    # Verified by rendering: draw.io accepts "data:image/svg+xml,<base64>".
    # The ";base64," spelling renders blank, because ";" ends the style token.
    assert "image=data:image/svg+xml," in style
    assert ";base64," not in style
    payload = style.split("image=data:image/svg+xml,")[1].split(";")[0]
    assert payload and ";" not in payload


def test_edge_label_background_defaults_to_white_and_is_overridable():
    """The plate masks the line running under a label, so it cannot simply be
    dropped. It CAN be recoloured: over a tinted zone a white plate reads as a
    sticker, while a plate matching the zone still masks and disappears."""
    helpers = load_template_helpers()
    root = helpers["root"]
    edge = helpers["edge"]
    box = helpers["box"]

    a = box(0, 0, 50, 50, "A", fill="#000000")
    b = box(200, 0, 50, 50, "B", fill="#000000")
    default_id = edge(a, b, label="x")
    tinted_id = edge(a, b, label="y", label_bg="#f3f0ff")

    styles = {c.get("id"): c.get("style") for c in root}
    assert "labelBackgroundColor=#ffffff;" in styles[default_id]
    assert "labelBackgroundColor=#f3f0ff;" in styles[tinted_id]


def test_half_an_anchor_pair_is_refused_at_build_time():
    """exitX without exitY used to emit "exitY=None" into the style, which
    crashed the validator. Failing here names the mistake instead."""
    import pytest

    helpers = load_template_helpers()
    box, edge = helpers["box"], helpers["edge"]
    a = box(0, 0, 50, 50, "A", fill="#000000")
    b = box(200, 0, 50, 50, "B", fill="#000000")

    with pytest.raises(ValueError, match="exitX"):
        edge(a, b, exitX=1)
    with pytest.raises(ValueError, match="entryX"):
        edge(a, b, entryX=0)


def test_raw_icon_reaches_a_name_outside_the_curated_families():
    """The catalog is a shortlist, not a whitelist. Without an escape hatch,
    only the six families in ICON_FAMILIES are reachable — and the docs
    promise any of draw.io's names works."""
    helpers = load_template_helpers()
    icon_style, raw_icon = helpers["icon_style"], helpers["raw_icon"]

    stencil = icon_style(raw_icon(shape="mxgraph.veeam.vbr"))
    image = icon_style(raw_icon(image="img/lib/ibm/analytics/analytics.svg"))

    assert "shape=mxgraph.veeam.vbr;" in stencil
    assert "shape=image;" in image
    assert "image=img/lib/ibm/analytics/analytics.svg;" in image


def test_search_prints_the_argument_the_helpers_take(capsys):
    # KI-14: fails if --search prints only the catalog key, which the docs told users to
    # convert by swapping a hyphen, so many rows became names the helpers cannot render.
    list_icons.main(["--search", "aks"])
    list_icons.main(["--search", "api gateway"])
    out = capsys.readouterr().out
    assert "azure:compute/Kubernetes_Services.svg" in out
    assert "aws:api_gateway" in out


def test_every_printed_argument_renders_a_known_icon(capsys):
    # KI-14: fails if an argument --search prints for a row, passed to icon_style() as
    # printed, is rejected or names something draw.io does not ship.
    sys.path.insert(0, str(SKILL_ROOT / "scripts"))
    from validate import icon_references, load_icon_names, parse_style

    universe = load_icon_names()
    icon_style = load_template_helpers()["icon_style"]
    bad = []
    for key in list_icons.load_catalog():
        list_icons.main(["--search", key])
        printed = next(
            line.split()[1]
            for line in capsys.readouterr().out.splitlines()
            if line.split()[0] == key
        )
        try:
            style = parse_style(icon_style(printed))
        except (KeyError, ValueError):
            bad.append(key)
            continue
        if any(
            kind == "name" and ref not in universe
            for kind, ref in icon_references(style)
        ):
            bad.append(key)
    assert bad == []


def test_a_wrapper_icon_without_a_fill_still_gets_one():
    # KI-15: fails if an AWS or Kubernetes tile with no fill passed draws its white
    # glyph on draw.io's default white fill.
    icon_style = load_template_helpers()["icon_style"]
    for icon in ("aws:lambda", "k8s:pod"):
        style = icon_style(icon)
        fill = next(
            (
                p.split("=", 1)[1]
                for p in style.split(";")
                if p.startswith("fillColor=")
            ),
            None,
        )
        assert fill not in (None, "none", "#ffffff", "#FFFFFF"), icon


def test_azure_rows_show_their_own_product():
    # KI-20: fails if an Azure row points at another service's SVG.
    catalog = list_icons.load_catalog()
    assert catalog["azure-sql"]["name"] == "databases/SQL_Database.svg"
    assert catalog["azure-app-service"]["name"] == "app_services/App_Services.svg"
    assert catalog["azure-vnet"]["name"] == "networking/Virtual_Networks.svg"
    assert catalog["azure-app-gateway"]["name"] == "networking/Application_Gateways.svg"
    assert (
        catalog["azure-container-apps"]["name"]
        == "other/Container_App_Environments.svg"
    )
