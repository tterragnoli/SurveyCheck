"""Validate survey points and identify anomalous elevations per code."""

from statistics import median

from totalstation_gpkg.config import (
    HEIGHT_TOLERANCE,
    MAD_THRESHOLD,
    MIN_GROUP_SIZE,
)
from totalstation_gpkg.csv_reader import PointRecord

MAD_NORMALIZATION = 0.6744897501960817


def _duplicate_messages(id_lines: dict[str, list[int]]) -> list[str]:
    messages = []
    for point_id in sorted(id_lines):
        line_numbers = id_lines[point_id]
        if len(line_numbers) > 1:
            lines = ", ".join(str(line) for line in line_numbers)
            messages.append(f"  Duplicate ID {point_id!r}: rows {lines}")

    if not messages:
        messages.append("  No duplicate IDs.")
    return messages


def _anomaly_messages(
    heights_by_code: dict[str, list[PointRecord]],
) -> list[str]:
    messages = []
    for code in sorted(heights_by_code):
        group = heights_by_code[code]
        if len(group) < MIN_GROUP_SIZE:
            continue

        heights = []
        for record in group:
            if record.z is not None:
                heights.append(record.z)

        group_median = median(heights)
        deviations = []
        for height in heights:
            deviations.append(abs(height - group_median))
        mad = median(deviations)

        for record in group:
            if record.z is None:
                continue
            difference = record.z - group_median
            if abs(difference) <= HEIGHT_TOLERANCE + 1e-12:
                continue

            score = None
            if mad != 0:
                score = MAD_NORMALIZATION * difference / mad
                if abs(score) <= MAD_THRESHOLD:
                    continue

            score_text = "MAD is zero"
            if score is not None:
                score_text = f"z-MAD={score:.2f}"
            messages.append(
                f"  Anomalous elevation: row {record.line_number}, "
                f"ID {record.point_id!r}, code {code!r}, "
                f"Z={record.z:g} ({score_text})"
            )

    if not messages:
        messages.append("  No anomalous elevations.")
    return messages


def validate_points(records: list[PointRecord]) -> dict[str, list[str]]:
    """Return ready-to-print validation messages grouped by category."""
    id_lines: dict[str, list[int]] = {}
    heights_by_code: dict[str, list[PointRecord]] = {}
    report = {
        "duplicates": [],
        "missing": [],
        "invalid": [],
        "anomalies": [],
    }

    for record in records:
        if record.point_id is not None:
            if record.point_id not in id_lines:
                id_lines[record.point_id] = []
            id_lines[record.point_id].append(record.line_number)

        for field in record.missing_fields:
            report["missing"].append(
                f"  Missing value: row {record.line_number}, field {field}"
            )
        for field in record.invalid_numeric_fields:
            report["invalid"].append(
                f"  Invalid number: row {record.line_number}, field {field}"
            )

        if record.code is not None and record.z is not None:
            if record.code not in heights_by_code:
                heights_by_code[record.code] = []
            heights_by_code[record.code].append(record)

    report["duplicates"] = _duplicate_messages(id_lines)
    if not report["missing"]:
        report["missing"].append("  No missing values.")
    if not report["invalid"]:
        report["invalid"].append("  No invalid numeric values.")
    report["anomalies"] = _anomaly_messages(heights_by_code)
    return report
