from __future__ import annotations

import json
from pathlib import Path

import streamlit as st

from restaurant_model import RestaurantDiagnosticModel, RestaurantInputs


st.set_page_config(page_title="Restaurant Feasibility Dashboard", page_icon="🍽", layout="wide")


def load_defaults() -> dict[str, object]:
    with open(Path("sample_input.json"), "r", encoding="utf-8") as file:
        return json.load(file)


AREA_OPTIONS = [
    "SBR",
    "Bodakdev",
    "SG Highway",
    "Rajpath/Rangoli",
    "CG Road",
    "Bopal/Ambli",
    "Thaltej",
    "Vastrapur",
    "Prahladnagar",
    "Satellite",
    "Ambawadi",
    "Nikol",
    "Others",
]

PRESETS = {
    "Workbook Sample": load_defaults(),
    "High Potential": {
        **load_defaults(),
        "restaurant_name": "Purement Prime",
        "area_name": "Bodakdev",
        "target_segment": "Premium",
        "average_spend": 650,
        "table_turnover_per_day": 3.4,
        "occupancy_rate": 0.78,
        "delivery_platform_revenue_share": 0.18,
        "food_rating": 4.5,
        "menu_variety_score": 8,
        "marketing": 45000,
    },
    "At Risk": {
        **load_defaults(),
        "restaurant_name": "Launch Lab Cafe",
        "area_name": "Others",
        "target_segment": "Gen Z-Students",
        "average_spend": 220,
        "occupancy_rate": 0.42,
        "repeat_customer_rate": 0.12,
        "food_wastage_rate": 0.18,
        "marketing": 7000,
        "food_rating": 3.2,
        "rent": 95000,
    },
}

def format_currency(value: float) -> str:
    return f"Rs {value:,.0f}"


def grade_with_badge(grade: str) -> str:
    if grade == "A+":
        return "A+ ⭐"
    if grade == "A":
        return "A ✅"
    if grade == "B":
        return "B ⚠️"
    if grade == "C":
        return "C 🔶"
    return "D 🔴"


def score_to_grade(score: float) -> str:
    if score >= 8.5:
        return "A+"
    if score >= 7:
        return "A"
    if score >= 6:
        return "B"
    if score >= 5:
        return "C"
    return "D"


def render_sidebar(defaults: dict[str, object]) -> dict[str, object]:
    st.sidebar.title("Restaurant Inputs")
    preset = st.sidebar.selectbox("Preset", list(PRESETS.keys()))
    if st.sidebar.button("Load preset"):
        st.session_state["defaults"] = PRESETS[preset].copy()
        st.rerun()

    current = st.session_state.get("defaults", defaults)

    st.sidebar.subheader("Concept")
    restaurant_name = st.sidebar.text_input("Restaurant name", value=str(current["restaurant_name"]))
    area_name = st.sidebar.selectbox("Location / Area", AREA_OPTIONS, index=AREA_OPTIONS.index(str(current["area_name"])))
    cuisine_type = st.sidebar.text_input("Cuisine type", value=str(current["cuisine_type"]))
    target_segment = st.sidebar.selectbox(
        "Primary target segment",
        ["Families", "Gen Z-Students", "Working Professionals", "Premium", "Groups"],
        index=["Families", "Gen Z-Students", "Working Professionals", "Premium", "Groups"].index(str(current["target_segment"])),
    )
    average_spend = st.sidebar.number_input("Average spend per customer", min_value=1.0, value=float(current["average_spend"]), step=50.0)
    dine_in_or_delivery_focus = st.sidebar.selectbox(
        "Dine-in or delivery focus",
        ["Dine-in", "Delivery-First", "Hybrid"],
        index=["Dine-in", "Delivery-First", "Hybrid"].index(str(current["dine_in_or_delivery_focus"])),
    )
    dietary_offering = st.sidebar.selectbox(
        "Dietary offering",
        ["Vegetarian", "Non-Vegetarian", "Both", "Jain-Friendly"],
        index=["Vegetarian", "Non-Vegetarian", "Both", "Jain-Friendly"].index(str(current["dietary_offering"])),
    )
    seasonal_menu = st.sidebar.selectbox("Seasonal menu", ["Yes", "No"], index=["Yes", "No"].index(str(current["seasonal_menu"])))

    st.sidebar.subheader("Operations")
    seating_capacity = st.sidebar.number_input("Seating capacity", min_value=1, value=int(current["seating_capacity"]))
    waiting_queue_capacity = st.sidebar.number_input("Waiting / queue capacity", min_value=0, value=int(current["waiting_queue_capacity"]))
    table_turnover_per_day = st.sidebar.number_input("Table turnover per day", min_value=0.1, value=float(current["table_turnover_per_day"]), step=0.1)
    occupancy_rate = st.sidebar.slider("Occupancy rate", 0.0, 1.0, float(current["occupancy_rate"]), 0.01)
    operating_days_per_month = st.sidebar.number_input("Operating days per month", min_value=1, max_value=31, value=int(current["operating_days_per_month"]))
    average_service_time_minutes = st.sidebar.number_input("Average service time (min)", min_value=1.0, value=float(current["average_service_time_minutes"]), step=1.0)
    avg_weekday_waiting_time_minutes = st.sidebar.number_input("Weekday waiting time (min)", min_value=0.0, value=float(current["avg_weekday_waiting_time_minutes"]), step=1.0)
    avg_weekend_waiting_time_minutes = st.sidebar.number_input("Weekend waiting time (min)", min_value=0.0, value=float(current["avg_weekend_waiting_time_minutes"]), step=1.0)
    repeat_customer_rate = st.sidebar.slider("Repeat customer rate", 0.0, 1.0, float(current["repeat_customer_rate"]), 0.01)
    customer_feedback_handling = st.sidebar.selectbox(
        "Customer feedback handling",
        ["Active", "Passive", "None"],
        index=["Active", "Passive", "None"].index(str(current["customer_feedback_handling"])),
    )
    food_wastage_rate = st.sidebar.slider("Food wastage rate", 0.0, 1.0, float(current["food_wastage_rate"]), 0.01)
    cleanliness_frequency = st.sidebar.selectbox(
        "Cleanliness frequency",
        ["Multiple times daily", "Daily", "Weekly"],
        index=["Multiple times daily", "Daily", "Weekly"].index(str(current["cleanliness_frequency"])),
    )
    pest_control = st.sidebar.selectbox("Pest control", ["Yes", "No"], index=["Yes", "No"].index(str(current["pest_control"])))
    inventory_management_system = st.sidebar.selectbox(
        "Inventory management system",
        ["Digital", "Manual", "None"],
        index=["Digital", "Manual", "None"].index(str(current["inventory_management_system"])),
    )

    st.sidebar.subheader("Marketing and Digital")
    instagram_active = st.sidebar.selectbox("Instagram active", ["Yes", "No"], index=["Yes", "No"].index(str(current["instagram_active"])))
    listed_on_zomato_swiggy = st.sidebar.selectbox("Listed on Zomato / Swiggy", ["Yes", "No"], index=["Yes", "No"].index(str(current["listed_on_zomato_swiggy"])))
    offers_discounts_running = st.sidebar.selectbox("Offers or discounts running", ["Yes", "No"], index=["Yes", "No"].index(str(current["offers_discounts_running"])))
    influencer_tieups = st.sidebar.selectbox("Influencer tie-ups", ["Yes", "No"], index=["Yes", "No"].index(str(current["influencer_tieups"])))
    delivery_platform_revenue_share = st.sidebar.slider("Revenue from delivery platforms", 0.0, 1.0, float(current["delivery_platform_revenue_share"]), 0.01)

    st.sidebar.subheader("Quality and Ambience")
    food_rating = st.sidebar.slider("Food rating (0-5)", 0.0, 5.0, float(current["food_rating"]), 0.1)
    interior_design_score = st.sidebar.slider("Interior design score", 1, 10, int(current["interior_design_score"]))
    lighting_quality_score = st.sidebar.slider("Lighting quality score", 1, 10, int(current["lighting_quality_score"]))
    seating_comfort_score = st.sidebar.slider("Seating comfort score", 1, 10, int(current["seating_comfort_score"]))
    space_layout_score = st.sidebar.slider("Space and layout score", 1, 10, int(current["space_layout_score"]))
    menu_variety_score = st.sidebar.slider("Menu variety score", 1, 10, int(current["menu_variety_score"]))

    st.sidebar.subheader("Monthly Costs")
    rent = st.sidebar.number_input("Rent", min_value=0.0, value=float(current["rent"]), step=5000.0)
    staff_salaries = st.sidebar.number_input("Staff salaries", min_value=0.0, value=float(current["staff_salaries"]), step=5000.0)
    food_and_beverage_cost = st.sidebar.number_input("Food and beverage cost", min_value=0.0, value=float(current["food_and_beverage_cost"]), step=5000.0)
    utilities = st.sidebar.number_input("Utilities", min_value=0.0, value=float(current["utilities"]), step=5000.0)
    marketing = st.sidebar.number_input("Marketing and promotions", min_value=0.0, value=float(current["marketing"]), step=5000.0)
    maintenance = st.sidebar.number_input("Maintenance and repairs", min_value=0.0, value=float(current["maintenance"]), step=5000.0)
    packaging_delivery = st.sidebar.number_input("Packaging and delivery", min_value=0.0, value=float(current["packaging_delivery"]), step=5000.0)
    other_operating_costs = st.sidebar.number_input("Other operating costs", min_value=0.0, value=float(current["other_operating_costs"]), step=5000.0)

    st.sidebar.subheader("Setup Investment")
    interior_ambience_setup = st.sidebar.number_input("Interior and ambience", min_value=0.0, value=float(current["interior_ambience_setup"]), step=10000.0)
    kitchen_equipment_setup = st.sidebar.number_input("Kitchen equipment setup", min_value=0.0, value=float(current["kitchen_equipment_setup"]), step=10000.0)
    furniture_fixtures = st.sidebar.number_input("Furniture and fixtures", min_value=0.0, value=float(current["furniture_fixtures"]), step=10000.0)
    licensing_compliance = st.sidebar.number_input("Licensing and compliance", min_value=0.0, value=float(current["licensing_compliance"]), step=5000.0)
    technology_setup = st.sidebar.number_input("Technology", min_value=0.0, value=float(current["technology_setup"]), step=5000.0)
    working_capital_reserve = st.sidebar.number_input("Working capital reserve", min_value=0.0, value=float(current["working_capital_reserve"]), step=10000.0)
    other_setup_costs = st.sidebar.number_input("Other setup costs", min_value=0.0, value=float(current["other_setup_costs"]), step=5000.0)

    values = {
        "restaurant_name": restaurant_name,
        "area_name": area_name,
        "cuisine_type": cuisine_type,
        "target_segment": target_segment,
        "average_spend": average_spend,
        "dine_in_or_delivery_focus": dine_in_or_delivery_focus,
        "dietary_offering": dietary_offering,
        "seasonal_menu": seasonal_menu,
        "seating_capacity": seating_capacity,
        "waiting_queue_capacity": waiting_queue_capacity,
        "table_turnover_per_day": table_turnover_per_day,
        "occupancy_rate": occupancy_rate,
        "operating_days_per_month": operating_days_per_month,
        "average_service_time_minutes": average_service_time_minutes,
        "avg_weekday_waiting_time_minutes": avg_weekday_waiting_time_minutes,
        "avg_weekend_waiting_time_minutes": avg_weekend_waiting_time_minutes,
        "repeat_customer_rate": repeat_customer_rate,
        "customer_feedback_handling": customer_feedback_handling,
        "food_wastage_rate": food_wastage_rate,
        "cleanliness_frequency": cleanliness_frequency,
        "pest_control": pest_control,
        "inventory_management_system": inventory_management_system,
        "instagram_active": instagram_active,
        "listed_on_zomato_swiggy": listed_on_zomato_swiggy,
        "offers_discounts_running": offers_discounts_running,
        "influencer_tieups": influencer_tieups,
        "delivery_platform_revenue_share": delivery_platform_revenue_share,
        "food_rating": food_rating,
        "interior_design_score": interior_design_score,
        "lighting_quality_score": lighting_quality_score,
        "seating_comfort_score": seating_comfort_score,
        "space_layout_score": space_layout_score,
        "menu_variety_score": menu_variety_score,
        "rent": rent,
        "staff_salaries": staff_salaries,
        "food_and_beverage_cost": food_and_beverage_cost,
        "utilities": utilities,
        "marketing": marketing,
        "maintenance": maintenance,
        "packaging_delivery": packaging_delivery,
        "other_operating_costs": other_operating_costs,
        "interior_ambience_setup": interior_ambience_setup,
        "kitchen_equipment_setup": kitchen_equipment_setup,
        "furniture_fixtures": furniture_fixtures,
        "licensing_compliance": licensing_compliance,
        "technology_setup": technology_setup,
        "working_capital_reserve": working_capital_reserve,
        "other_setup_costs": other_setup_costs,
    }
    st.session_state["defaults"] = values.copy()
    return values


def render_dashboard(result: dict[str, object]) -> None:
    profile = result["restaurant_profile"]
    demand = result["demand_analysis"]
    execution = result["execution_analysis"]
    combined = result["combined_analysis"]
    revenue = result["revenue_analysis"]
    profitability = result["profitability_analysis"]
    cost_analysis = result["cost_analysis"]
    diagnostics = result["diagnostics"]

    st.title("Restaurant Feasibility Dashboard")
    st.subheader(profile["restaurant_name"])
    st.caption(f"{profile['area_name']} | {profile['cuisine_type']} | {profile['target_segment']}")

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Demand Score", demand["demand_score"])
    c2.metric("Execution Score", execution["execution_score"])
    c3.metric("Combined Score", combined["combined_score"])
    c4.metric("Final Grade", combined["final_grade"])
    st.info(f"Business Viability: {profitability['viability_verdict']}")

    left, right = st.columns([1.15, 1])

    with left:
        st.subheader("Revenue and Profitability")
        p1, p2 = st.columns(2)
        p1.metric("Adjusted Revenue", format_currency(revenue["adjusted_monthly_revenue"]))
        p2.metric("Monthly Profit", format_currency(profitability["monthly_profit"]))
        p3, p4 = st.columns(2)
        p3.metric("Break-even (months)", profitability["break_even_months"] or "No break-even")
        p4.metric("Revenue Multiplier", f"{combined['revenue_multiplier']:.2f}")
        st.caption(
            f"Base Monthly Revenue: {format_currency(revenue['base_monthly_revenue'])} | "
            f"Conservative: {format_currency(revenue['conservative_revenue'])} | "
            f"Optimistic: {format_currency(revenue['optimistic_revenue'])}"
        )

        st.subheader("Recommendations")
        for flag in diagnostics["risk_flags"]:
            st.write(f"- {flag}")

    with right:
        st.subheader("Score Breakdown")
        block_scores = execution["block_scores"]
        score_rows = [
            {"Dimension": "Demand Score", "Score / 10": f"{demand['demand_score']:.2f}", "Grade": grade_with_badge(demand["demand_grade"])},
            {"Dimension": "Execution Score", "Score / 10": f"{execution['execution_score']:.2f}", "Grade": grade_with_badge(execution["execution_grade"])},
            {
                "Dimension": "Marketing Score",
                "Score / 10": f"{block_scores['marketing_discovery']['block_score']:.2f}",
                "Grade": grade_with_badge(score_to_grade(block_scores["marketing_discovery"]["block_score"])),
            },
            {
                "Dimension": "Capacity Score",
                "Score / 10": f"{block_scores['capacity_crowd_handling']['block_score']:.2f}",
                "Grade": grade_with_badge(score_to_grade(block_scores["capacity_crowd_handling"]["block_score"])),
            },
            {
                "Dimension": "Operations Score",
                "Score / 10": f"{block_scores['operations_hygiene']['block_score']:.2f}",
                "Grade": grade_with_badge(score_to_grade(block_scores["operations_hygiene"]["block_score"])),
            },
            {
                "Dimension": "Customer Performance Score",
                "Score / 10": f"{block_scores['customer_performance']['block_score']:.2f}",
                "Grade": grade_with_badge(score_to_grade(block_scores["customer_performance"]["block_score"])),
            },
            {"Dimension": "COMBINED FINAL SCORE", "Score / 10": f"{combined['combined_score']:.2f}", "Grade": grade_with_badge(combined["final_grade"])},
        ]
        st.table(score_rows)

        st.subheader("Cost Health")
        rows = []
        for name, details in cost_analysis["cost_breakdown"].items():
            rows.append(
                {
                    "Cost Head": name.replace("_", " ").title(),
                    "Monthly Cost": format_currency(details["monthly_cost"]),
                    "Share of Revenue": f"{details['share_of_revenue'] * 100:.1f}%",
                    "Status": details["status"],
                }
            )
        st.dataframe(rows, use_container_width=True, hide_index=True)

    with st.expander("Detailed JSON Output"):
        st.json(result)


def main() -> None:
    defaults = st.session_state.get("defaults", load_defaults())
    values = render_sidebar(defaults)

    try:
        result = RestaurantDiagnosticModel().evaluate(RestaurantInputs(**values))
    except ValueError as exc:
        st.error(str(exc))
        return

    render_dashboard(result)


if __name__ == "__main__":
    main()
