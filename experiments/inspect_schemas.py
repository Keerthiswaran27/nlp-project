import datasets
import sys

def inspect_dataset(name):
    print(f"=== Inspecting {name} ===")
    try:
        if name == "averitec":
            ds = datasets.load_dataset("averitec/averitec", split="train", streaming=True)
        elif name == "feverous":
            ds = datasets.load_dataset("fever/feverous", split="train", streaming=True)
        else:
            return
            
        first = next(iter(ds))
        for k, v in first.items():
            print(f"{k}: {type(v)} = {str(v)[:100]}...")
            
    except Exception as e:
        print(f"Failed to load {name}: {e}")

if __name__ == "__main__":
    inspect_dataset("averitec")
    inspect_dataset("feverous")
