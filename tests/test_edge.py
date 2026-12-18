"""Tests for the template's edge() helper: how it draws line jumps."""

import pytest
from test_icons import load_template_helpers


def edge_style(helpers, **kw):
    cid = helpers["edge"]("a", "b", **kw)
    cell = helpers["root"].find(f"mxCell[@id='{cid}']")
    return cell.get("style")


def test_jump_true_draws_the_line_style():
    # Fails if jump=True still emits the old gap style.
    style = edge_style(load_template_helpers(), jump=True)

    assert "jumpStyle=line;" in style


def test_jump_names_a_style_for_one_edge():
    # Fails if a style name is read as plain True and gets the default.
    style = edge_style(load_template_helpers(), jump="arc")

    assert "jumpStyle=arc;" in style


def test_jump_style_constant_sets_the_diagram_default():
    # Fails if edge() hard-codes the default instead of reading JUMP_STYLE.
    helpers = load_template_helpers()
    helpers["JUMP_STYLE"] = "sharp"

    assert "jumpStyle=sharp;" in edge_style(helpers, jump=True)


def test_unknown_jump_style_is_refused():
    # Fails if a typo reaches the style, where draw.io ignores it silently.
    with pytest.raises(ValueError, match="jump"):
        edge_style(load_template_helpers(), jump="hoop")


def test_no_jump_by_default():
    # Fails if edges start jumping without being asked to.
    assert "jumpStyle" not in edge_style(load_template_helpers())
