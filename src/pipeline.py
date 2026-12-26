from .cleaning import run_pipeline
from .analytics import build_answer_table
import json

def main():
    quality = run_pipeline()
    answers, city, _, margin_city = build_answer_table()
    print("\nDATA QUALITY")
    print(json.dumps(quality, indent=2))
    print("\n12 BUSINESS ANSWERS")
    print(answers.to_string(index=False))
    print("\nCITY NET GMV")
    print(city.to_string(index=False))
    print("\nNIGHT CONTRIBUTION MARGIN BY CITY")
    print(margin_city.to_string())

if __name__ == "__main__":
    main()
