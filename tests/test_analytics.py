from src.cleaning import run_pipeline
from src.analytics import load_orders, build_answer_table

def test_pipeline_and_kpi_contract():
    run_pipeline()
    orders = load_orders()
    assert orders["order_id"].is_unique
    assert orders["is_test"].sum() == 0
    assert set(orders["city"].unique()) <= {"Bengaluru", "Mumbai", "Gurugram", "Hyderabad"}
    answers, city, _, margin_city = build_answer_table(orders)
    assert len(answers) == 12
    assert len(city) == 4
    assert len(margin_city) == 4
