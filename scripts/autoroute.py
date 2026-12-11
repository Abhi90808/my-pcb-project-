import os
import sys
import subprocess
import pcbnew

if len(sys.argv) < 2:
    print("Usage: python3 autoroute.py <path_to_kicad_pcb>")
    sys.exit(1)

pcb_path = sys.argv[1]
dsn_path = pcb_path.replace(".kicad_pcb", ".dsn")
ses_path = pcb_path.replace(".kicad_pcb", ".ses")

board = pcbnew.LoadBoard(pcb_path)
pcbnew.ExportSpecctraDSN(board, dsn_path)
print(f"Exported DSN: {dsn_path}")

jar_path = subprocess.check_output(
    "find / -name 'freerouting*.jar' 2>/dev/null | head -n 1", shell=True
).decode().strip()

if not jar_path:
    raise FileNotFoundError("FreeRouting JAR not found in container")

subprocess.run([
    "java", "-jar", jar_path,
    "-de", dsn_path,
    "-do", ses_path,
    "-mp", "20"
], check=True)
print(f"Routing complete: {ses_path}")

pcbnew.ImportSpecctraSES(board, ses_path)
filler = pcbnew.ZONE_FILLER(board)
filler.Fill(board.Zones())
pcbnew.SaveBoard(pcb_path, board)
print(f"Saved routed board: {pcb_path}")
