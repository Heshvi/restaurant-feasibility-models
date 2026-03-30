from __future__ import annotations

from dataclasses import dataclass


@dataclass(slots=True)
class RestaurantInputs:
    restaurant_name: str
    area_name: str
    cuisine_type: str
    target_segment: str
    average_spend: float
    dine_in_or_delivery_focus: str
    dietary_offering: str
    seasonal_menu: str
    seating_capacity: int
    waiting_queue_capacity: int
    table_turnover_per_day: float
    occupancy_rate: float
    operating_days_per_month: int
    average_service_time_minutes: float
    avg_weekday_waiting_time_minutes: float
    avg_weekend_waiting_time_minutes: float
    repeat_customer_rate: float
    customer_feedback_handling: str
    food_wastage_rate: float
    cleanliness_frequency: str
    pest_control: str
    inventory_management_system: str
    instagram_active: str
    listed_on_zomato_swiggy: str
    offers_discounts_running: str
    influencer_tieups: str
    delivery_platform_revenue_share: float
    food_rating: float
    interior_design_score: float
    lighting_quality_score: float
    seating_comfort_score: float
    space_layout_score: float
    menu_variety_score: float
    rent: float
    staff_salaries: float
    food_and_beverage_cost: float
    utilities: float
    marketing: float
    maintenance: float
    packaging_delivery: float
    other_operating_costs: float
    interior_ambience_setup: float
    kitchen_equipment_setup: float
    furniture_fixtures: float
    licensing_compliance: float
    technology_setup: float
    working_capital_reserve: float
    other_setup_costs: float

    def validate(self) -> None:
        bounded_ten_scores = {
            "interior_design_score": self.interior_design_score,
            "lighting_quality_score": self.lighting_quality_score,
            "seating_comfort_score": self.seating_comfort_score,
            "space_layout_score": self.space_layout_score,
            "menu_variety_score": self.menu_variety_score,
        }
        for name, value in bounded_ten_scores.items():
            if not 1 <= value <= 10:
                raise ValueError(f"{name} must be between 1 and 10. Got {value}.")

        if not 0 <= self.food_rating <= 5:
            raise ValueError("food_rating must be between 0 and 5.")

        bounded_rates = {
            "occupancy_rate": self.occupancy_rate,
            "repeat_customer_rate": self.repeat_customer_rate,
            "food_wastage_rate": self.food_wastage_rate,
            "delivery_platform_revenue_share": self.delivery_platform_revenue_share,
        }
        for name, value in bounded_rates.items():
            if not 0 <= value <= 1:
                raise ValueError(f"{name} must be between 0 and 1. Got {value}.")

        positive_fields = {
            "average_spend": self.average_spend,
            "seating_capacity": self.seating_capacity,
            "table_turnover_per_day": self.table_turnover_per_day,
            "operating_days_per_month": self.operating_days_per_month,
            "average_service_time_minutes": self.average_service_time_minutes,
        }
        for name, value in positive_fields.items():
            if value <= 0:
                raise ValueError(f"{name} must be greater than 0. Got {value}.")

        non_negative_fields = {
            "waiting_queue_capacity": self.waiting_queue_capacity,
            "avg_weekday_waiting_time_minutes": self.avg_weekday_waiting_time_minutes,
            "avg_weekend_waiting_time_minutes": self.avg_weekend_waiting_time_minutes,
            "rent": self.rent,
            "staff_salaries": self.staff_salaries,
            "food_and_beverage_cost": self.food_and_beverage_cost,
            "utilities": self.utilities,
            "marketing": self.marketing,
            "maintenance": self.maintenance,
            "packaging_delivery": self.packaging_delivery,
            "other_operating_costs": self.other_operating_costs,
        }
        for name, value in non_negative_fields.items():
            if value < 0:
                raise ValueError(f"{name} cannot be negative. Got {value}.")
