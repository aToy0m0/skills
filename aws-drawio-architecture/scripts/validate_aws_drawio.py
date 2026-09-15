from __future__ import annotations

import argparse
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path


def style_map(style: str) -> dict[str, str]:
    result: dict[str, str] = {}
    for entry in style.split(";"):
        if "=" not in entry:
            continue
        key, value = entry.split("=", 1)
        result[key] = value
    return result


def duplicate_style_keys(style: str) -> set[str]:
    seen: set[str] = set()
    duplicates: set[str] = set()
    for entry in style.split(";"):
        if "=" not in entry:
            continue
        key = entry.split("=", 1)[0]
        if key in seen:
            duplicates.add(key)
        seen.add(key)
    return duplicates


def validate(path: Path) -> list[str]:
    errors: list[str] = []
    try:
        root = ET.parse(path).getroot()
    except (ET.ParseError, OSError) as exc:
        return [f"XMLを読み込めない: {exc}"]

    models = root.findall(".//mxGraphModel")
    if not models:
        errors.append("mxGraphModelがない")

    aws_icons = 0
    icon_sizes: set[tuple[str, str]] = set()
    cells_by_id = {
        cell.get("id", ""): cell for cell in root.findall(".//mxCell")
    }
    for cell in root.findall(".//mxCell"):
        style = cell.get("style", "")
        props = style_map(style)
        duplicates = duplicate_style_keys(style)
        if duplicates:
            errors.append(
                f"{cell.get('id', '<idなし>')}: styleに重複キーがある: "
                + ", ".join(sorted(duplicates))
            )
        if props.get("container") == "1":
            cell_id = cell.get("id", "<idなし>")
            if props.get("collapsible") != "0":
                errors.append(f"{cell_id}: containerにはcollapsible=0を明示する")
            if props.get("fillColor", "").lower() not in {"", "none"}:
                errors.append(f"{cell_id}: グループ境界の背景はfillColor=noneにする")

        parent = cells_by_id.get(cell.get("parent", ""))
        geometry = cell.find("mxGeometry")
        if parent is not None and geometry is not None:
            parent_props = style_map(parent.get("style", ""))
            try:
                width = float(geometry.get("width", "0"))
                height = float(geometry.get("height", "0"))
                x = float(geometry.get("x", "0"))
                y = float(geometry.get("y", "0"))
            except ValueError:
                width = height = x = y = -1
            is_group_marker = (
                parent_props.get("container") == "1"
                and width == 32
                and height == 32
                and 0 <= x <= 16
                and 0 <= y <= 16
                and props.get("shape") in {"image", "mxgraph.aws4.resourceIcon"}
            )
            if is_group_marker and (x != 0 or y != 0):
                errors.append(
                    f"{cell.get('id', '<idなし>')}: グループマーカーは"
                    "境界左上へx=0,y=0で隙間なく配置する"
                )

        if "mxgraph.aws4" not in style:
            continue
        if props.get("shape") != "mxgraph.aws4.resourceIcon":
            continue
        aws_icons += 1
        cell_id = cell.get("id", "<idなし>")
        is_group_marker = cell_id.endswith("-group-icon")
        res_icon = props.get("resIcon", "")
        if not res_icon.startswith("mxgraph.aws4."):
            errors.append(f"{cell_id}: resIconがAWS4図形ではない")
        if props.get("strokeColor", "").lower() != "#ffffff":
            errors.append(f"{cell_id}: strokeColorは#ffffffにする")
        if props.get("fillColor", "").lower() in {"", "none"}:
            errors.append(f"{cell_id}: fillColorがない")
        if res_icon == "mxgraph.aws4.bedrock_agentcore":
            if props.get("fillColor", "").lower() != "#01a88d":
                errors.append(f"{cell_id}: AgentCoreのfillColorは#01A88Dにする")
            if props.get("strokeColor", "").lower() != "#ffffff":
                errors.append(f"{cell_id}: AgentCoreの白いglyph用strokeColorがない")
        geometry = cell.find("mxGeometry")
        if geometry is None:
            errors.append(f"{cell_id}: mxGeometryがない")
        else:
            width = geometry.get("width", "")
            height = geometry.get("height", "")
            if width != height:
                errors.append(f"{cell_id}: AWSサービスアイコンの縦横比が1:1ではない")
            if not is_group_marker:
                icon_sizes.add((width, height))

        if is_group_marker:
            continue
        label = cells_by_id.get(f"{cell_id}-label")
        if label is None:
            errors.append(f"{cell_id}: 対応する{cell_id}-labelがない")
            continue
        label_props = style_map(label.get("style", ""))
        if label_props.get("fontFamily", "").lower() != "arial":
            errors.append(f"{cell_id}-label: fontFamilyはArialにする")
        if label_props.get("fontSize") != "12":
            errors.append(f"{cell_id}-label: fontSizeは12にする")
        lines = re.split(r"<br\s*/?>", label.get("value", ""), flags=re.IGNORECASE)
        if len(lines) > 2:
            errors.append(f"{cell_id}-label: AWSサービス名は2行以内にする")
        if any(line.strip() in {"AWS", "Amazon"} for line in lines):
            errors.append(f"{cell_id}-label: AWS/Amazonをサービス名から切り離さない")

    if aws_icons == 0:
        errors.append("AWS resourceIconがない")
    if len(icon_sizes) > 1:
        errors.append(
            "AWSサービスアイコンのサイズが統一されていない: "
            + ", ".join(f"{width}x{height}" for width, height in sorted(icon_sizes))
        )

    for cell in root.findall(".//mxCell"):
        style = cell.get("style", "")
        if "image=http://" in style or "image=https://" in style:
            errors.append(f"{cell.get('id', '<idなし>')}: 外部URL画像を参照している")
        if "shape=image" in style:
            label = cells_by_id.get(f"{cell.get('id', '')}-label")
            label_value = label.get("value", "") if label is not None else ""
            if "AgentCore" in label_value:
                errors.append(
                    f"{cell.get('id', '<idなし>')}: Amazon Bedrock AgentCoreは"
                    "resIcon=mxgraph.aws4.bedrock_agentcoreを使用する"
                )

    print(f"AWS resourceIcon: {aws_icons}")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("drawio", type=Path)
    args = parser.parse_args()
    errors = validate(args.drawio)
    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        return 1
    print("OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
