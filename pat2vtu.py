from __future__ import annotations

import argparse
from pathlib import Path

import meshio
import numpy as np


def _normalize_cell_block(cell_type: str, data):
    """Adjust known malformed BDF cell blocks for VTU output compatibility."""
    if cell_type == "hexahedron" and data.shape[1] == 6:
        # Some BDF exports label 6-node wedge cells as CHEXA.
        return "wedge", data
    return cell_type, data


def _parse_grid_ids(bdf_path: Path) -> list[int]:
    grid_ids: list[int] = []
    for raw in bdf_path.read_text(encoding="utf-8", errors="ignore").splitlines():
        line = raw.strip()
        if not line or line.startswith("$"):
            continue
        if line.startswith("GRID"):
            tokens = line.split()
            if len(tokens) >= 2 and tokens[1].lstrip("+-").isdigit():
                grid_ids.append(int(tokens[1]))
    return grid_ids


def _parse_chexa_entries(bdf_path: Path) -> list[tuple[int, list[int]]]:
    lines = bdf_path.read_text(encoding="utf-8", errors="ignore").splitlines()
    entries: list[tuple[int, list[int]]] = []
    i = 0

    while i < len(lines):
        stripped = lines[i].strip()
        if not stripped or stripped.startswith("$"):
            i += 1
            continue

        if stripped.startswith("CHEXA"):
            tokens = stripped.split()
            if len(tokens) < 4:
                i += 1
                continue

            eid = int(tokens[1])
            nodes = [int(t) for t in tokens[3:] if t.lstrip("+-").isdigit()]
            i += 1

            while i < len(lines):
                cont = lines[i].strip()
                if not cont or cont.startswith("$"):
                    i += 1
                    continue
                head = cont.split()[0]
                if not (head[0].isdigit() or head[0] in "+-"):
                    break
                nodes.extend(int(t) for t in cont.split() if t.lstrip("+-").isdigit())
                i += 1

            entries.append((eid, nodes))
            continue

        i += 1

    return entries


def _repair_chexa_cells_from_bdf(input_path: Path, mesh: meshio.Mesh, linearize: bool):
    grid_ids = _parse_grid_ids(input_path)
    chexa_entries = _parse_chexa_entries(input_path)
    if not grid_ids or not chexa_entries:
        return None

    if len(grid_ids) != len(mesh.points):
        return None

    node_to_index = {nid: idx for idx, nid in enumerate(grid_ids)}

    c8: list[list[int]] = []
    c20: list[list[int]] = []
    refs8: list[int] = []
    refs20: list[int] = []

    for eid, node_ids in chexa_entries:
        if len(node_ids) >= 20:
            try:
                c20.append([node_to_index[n] for n in node_ids[:20]])
                refs20.append(eid)
            except KeyError:
                continue
        elif len(node_ids) >= 8:
            try:
                c8.append([node_to_index[n] for n in node_ids[:8]])
                refs8.append(eid)
            except KeyError:
                continue

    cells = []
    cell_data = {"nastran:ref": []}
    if c20:
        if linearize:
            c20_linear = np.asarray(c20, dtype=np.int64)[:, :8]
            cells.append(("hexahedron", c20_linear))
        else:
            cells.append(("hexahedron20", np.asarray(c20, dtype=np.int64)))
        cell_data["nastran:ref"].append(np.asarray(refs20, dtype=np.int64))
    if c8:
        cells.append(("hexahedron", np.asarray(c8, dtype=np.int64)))
        cell_data["nastran:ref"].append(np.asarray(refs8, dtype=np.int64))

    if not cells:
        return None
    return cells, cell_data


def convert_bdf_to_vtu(input_path: Path, output_path: Path, linearize: bool = False) -> None:
    mesh = meshio.read(input_path)

    # Try raw CHEXA repair first when meshio misreads CHEXA connectivity.
    has_hexa6 = any(
        cell_block.type == "hexahedron" and cell_block.data.shape[1] == 6
        for cell_block in mesh.cells
    )
    if has_hexa6:
        repaired = _repair_chexa_cells_from_bdf(input_path, mesh, linearize)
        if repaired is not None:
            normalized_cells, repaired_cell_data = repaired
            out_mesh = meshio.Mesh(
                points=mesh.points,
                cells=normalized_cells,
                point_data=mesh.point_data,
                cell_data=repaired_cell_data,
                field_data=mesh.field_data,
                point_sets=mesh.point_sets,
                cell_sets=mesh.cell_sets,
            )
            meshio.write(output_path, out_mesh)
            return

    normalized_cells = []
    for cell_block in mesh.cells:
        cell_type, cell_data = _normalize_cell_block(cell_block.type, cell_block.data)
        normalized_cells.append((cell_type, cell_data))

    out_mesh = meshio.Mesh(
        points=mesh.points,
        cells=normalized_cells,
        point_data=mesh.point_data,
        cell_data=mesh.cell_data,
        field_data=mesh.field_data,
        point_sets=mesh.point_sets,
        cell_sets=mesh.cell_sets,
    )

    meshio.write(output_path, out_mesh)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Convert BDF to VTU with compatibility fixes for similar Nastran exports."
    )
    parser.add_argument("input", type=Path, help="Input BDF file path")
    parser.add_argument(
        "output",
        type=Path,
        nargs="?",
        help="Output VTU file path (default: same name with .vtu)",
    )
    parser.add_argument(
        "--linearize",
        action="store_true",
        help="Export quadratic CHEXA20 as linear hexahedron (8-node) to reduce rendering artifacts.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    input_path = args.input
    output_path = args.output or input_path.with_suffix(".vtu")

    if not input_path.exists():
        raise FileNotFoundError(f"Input file not found: {input_path}")

    convert_bdf_to_vtu(input_path, output_path, linearize=args.linearize)
    print(f"Converted: {input_path} -> {output_path}")


if __name__ == "__main__":
    main()
