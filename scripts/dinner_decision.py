import pathlib
import sys

# Il demo vive in scripts/ ma il router è alla radice del repo.
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

from router import handle_choice

def decide_dinner():
    prompt = "stasera mangio pasta o riso?"
    options = ["pasta", "riso"]
    scelta = handle_choice(prompt, options)
    print(f"Domanda: {prompt}")
    print(f"Scelta di Laya: {scelta}")

if __name__ == "__main__":
    decide_dinner()
