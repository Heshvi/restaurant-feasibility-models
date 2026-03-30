from __future__ import annotations

from dataclasses import asdict
from math import ceil
from typing import Any

from .schemas import RestaurantInputs


class RestaurantDiagnosticModel:
    """Rule-based diagnostic model derived from the v2 Excel feasibility workbook."""

    LOCATION_SCORE_MAP = {
        "SBR": 10,
        "Bodakdev": 9,
        "SG Highway": 9,
        "Rajpath/Rangoli": 8,
        "CG Road": 7,
        "Bopal/Ambli": 7,
        "Thaltej": 7,
        "Vastrapur": 6,
        "Prahladnagar": 6,
        "Satellite": 5,
        "Ambawadi": 5,
        "Nikol": 5,
        "Others": 4,
    }

    DEMAND_WEIGHTS = {
        "food_quality": 0.18,
        "price_market_fit": 0.15,
        "ambience": 0.13,
        "location": 0.12,
        "menu_fit": 0.11,
        "dietary_fit": 0.10,
        "menu_variety": 0.08,
        "concept_alignment": 0.08,
        "service_model_fit": 0.05,
    }

    EXECUTION_WEIGHTS = {
        "marketing_discovery": 0.30,
        "capacity_crowd_handling": 0.20,
        "operations_hygiene": 0.25,
        "customer_performance": 0.25,
    }

    COST_BENCHMARKS = {
        "food_and_beverage_cost": (0.25, 0.35),
        "staff_salaries": (0.20, 0.30),
        "rent": (0.08, 0.15),
        "marketing": (0.03, 0.06),
        "utilities": (0.05, 0.10),
        "maintenance": (0.01, 0.03),
        "packaging_delivery": (0.02, 0.05),
        "other_operating_costs": (0.01, 0.04),
    }

    def evaluate(self, inputs: RestaurantInputs) -> dict[str, Any]:
        inputs.validate()

        demand_breakdown = self._calculate_demand_breakdown(inputs)
        demand_score = sum(item["weighted_score"] for item in demand_breakdown.values())
        demand_grade = self._grade_label(demand_score)

        execution_breakdown = self._calculate_execution_breakdown(inputs)
        execution_score = sum(item["contribution"] for item in execution_breakdown.values())
        execution_grade = self._grade_label(execution_score)

        combined_score = 0.6 * demand_score + 0.4 * execution_score
        final_grade = self._grade_label(combined_score)
        revenue_multiplier = self._revenue_multiplier(combined_score)

        revenue_metrics = self._calculate_revenue(inputs, revenue_multiplier)
        cost_metrics = self._calculate_costs(inputs, revenue_metrics["adjusted_monthly_revenue"])
        profitability = self._calculate_profitability(
            revenue_metrics=revenue_metrics,
            cost_metrics=cost_metrics,
            total_initial_investment=self._total_initial_investment(inputs),
        )
        diagnostics = self._generate_diagnostics(
            inputs=inputs,
            demand_score=demand_score,
            execution_breakdown=execution_breakdown,
            cost_metrics=cost_metrics,
            profitability=profitability,
        )

        return {
            "restaurant_profile": {
                "restaurant_name": inputs.restaurant_name,
                "area_name": inputs.area_name,
                "cuisine_type": inputs.cuisine_type,
                "target_segment": inputs.target_segment,
            },
            "inputs": asdict(inputs),
            "demand_analysis": {
                "demand_score": round(demand_score, 2),
                "demand_grade": demand_grade,
                "weighted_components": demand_breakdown,
            },
            "execution_analysis": {
                "execution_score": round(execution_score, 2),
                "execution_grade": execution_grade,
                "block_scores": execution_breakdown,
            },
            "combined_analysis": {
                "combined_score": round(combined_score, 2),
                "final_grade": final_grade,
                "revenue_multiplier": revenue_multiplier,
            },
            "revenue_analysis": revenue_metrics,
            "cost_analysis": cost_metrics,
            "profitability_analysis": profitability,
            "diagnostics": diagnostics,
        }

    def _calculate_demand_breakdown(self, inputs: RestaurantInputs) -> dict[str, dict[str, float]]:
        raw_scores = {
            "food_quality": self._food_quality_score(inputs.food_rating),
            "price_market_fit": self._price_market_fit_score(inputs.target_segment, inputs.average_spend),
            "ambience": round(
                (
                    inputs.interior_design_score
                    + inputs.lighting_quality_score
                    + inputs.seating_comfort_score
                    + inputs.space_layout_score
                ) / 4,
                2,
            ),
            "location": self.LOCATION_SCORE_MAP.get(inputs.area_name, 4),
            "menu_fit": min(10, inputs.menu_variety_score + (1 if inputs.seasonal_menu == "Yes" else 0)),
            "dietary_fit": self._dietary_fit_score(inputs.dietary_offering),
            "menu_variety": inputs.menu_variety_score,
            "concept_alignment": self._concept_alignment_score(inputs.target_segment),
            "service_model_fit": self._service_model_fit_score(inputs.dine_in_or_delivery_focus),
        }

        breakdown: dict[str, dict[str, float]] = {}
        for factor, raw_score in raw_scores.items():
            weight = self.DEMAND_WEIGHTS[factor]
            breakdown[factor] = {
                "weight": weight,
                "score": round(raw_score, 2),
                "weighted_score": round(raw_score * weight, 3),
            }
        return breakdown

    def _calculate_execution_breakdown(self, inputs: RestaurantInputs) -> dict[str, dict[str, float]]:
        marketing_base_score = (
            (2.5 if inputs.instagram_active == "Yes" else 0)
            + (2.5 if inputs.listed_on_zomato_swiggy == "Yes" else 0)
            + (2.5 if inputs.offers_discounts_running == "Yes" else 0)
            + (2.5 if inputs.influencer_tieups == "Yes" else 0)
        )
        delivery_dependency_score = self._delivery_dependency_score(inputs.delivery_platform_revenue_share)
        marketing_discovery_score = round((marketing_base_score + delivery_dependency_score) / 2, 2)

        capacity_score = round(
            (
                min(10, max(1, inputs.seating_capacity / 10))
                + min(10, max(1, inputs.waiting_queue_capacity / 2))
                + self._wait_time_score(inputs.avg_weekday_waiting_time_minutes)
                + self._wait_time_score(inputs.avg_weekend_waiting_time_minutes)
            ) / 4,
            2,
        )

        operations_score = round(
            (
                self._cleanliness_score(inputs.cleanliness_frequency)
                + self._pest_control_score(inputs.pest_control)
                + self._inventory_score(inputs.inventory_management_system)
                + self._wastage_score(inputs.food_wastage_rate)
            ) / 4,
            2,
        )

        customer_performance_score = round(
            (
                self._repeat_customer_score(inputs.repeat_customer_rate)
                + self._feedback_score(inputs.customer_feedback_handling)
                + self._service_time_score(inputs.average_service_time_minutes)
            ) / 3,
            2,
        )

        raw_block_scores = {
            "marketing_discovery": marketing_discovery_score,
            "capacity_crowd_handling": capacity_score,
            "operations_hygiene": operations_score,
            "customer_performance": customer_performance_score,
        }

        breakdown: dict[str, dict[str, float]] = {}
        for block, block_score in raw_block_scores.items():
            weight = self.EXECUTION_WEIGHTS[block]
            breakdown[block] = {
                "weight": weight,
                "block_score": round(block_score, 2),
                "contribution": round(block_score * weight, 3),
            }
        return breakdown

    def _calculate_revenue(self, inputs: RestaurantInputs, revenue_multiplier: float) -> dict[str, float]:
        customers_per_day = inputs.seating_capacity * inputs.table_turnover_per_day * inputs.occupancy_rate
        customers_per_month = customers_per_day * inputs.operating_days_per_month
        base_monthly_revenue = customers_per_month * inputs.average_spend
        adjusted_monthly_revenue = base_monthly_revenue * revenue_multiplier

        return {
            "customers_per_day": round(customers_per_day, 2),
            "customers_per_month": round(customers_per_month, 2),
            "base_monthly_revenue": round(base_monthly_revenue, 2),
            "revenue_multiplier": revenue_multiplier,
            "adjusted_monthly_revenue": round(adjusted_monthly_revenue, 2),
            "conservative_revenue": round(adjusted_monthly_revenue * 0.85, 2),
            "base_case_revenue": round(adjusted_monthly_revenue, 2),
            "optimistic_revenue": round(adjusted_monthly_revenue * 1.15, 2),
            "year_1_revenue": round(adjusted_monthly_revenue * 12, 2),
            "year_2_revenue": round(adjusted_monthly_revenue * 12 * 1.10, 2),
            "year_3_revenue": round(adjusted_monthly_revenue * 12 * 1.10 * 1.15, 2),
        }

    def _calculate_costs(self, inputs: RestaurantInputs, adjusted_monthly_revenue: float) -> dict[str, Any]:
        monthly_costs = {
            "food_and_beverage_cost": inputs.food_and_beverage_cost,
            "staff_salaries": inputs.staff_salaries,
            "rent": inputs.rent,
            "marketing": inputs.marketing,
            "utilities": inputs.utilities,
            "maintenance": inputs.maintenance,
            "packaging_delivery": inputs.packaging_delivery,
            "other_operating_costs": inputs.other_operating_costs,
        }

        benchmark_rows: dict[str, dict[str, float | str]] = {}
        healthy_count = 0
        for cost_name, amount in monthly_costs.items():
            ratio = 0.0 if adjusted_monthly_revenue <= 0 else amount / adjusted_monthly_revenue
            benchmark_min, benchmark_max = self.COST_BENCHMARKS[cost_name]
            if adjusted_monthly_revenue <= 0:
                status = "No revenue"
            elif ratio < benchmark_min:
                status = "Underinvestment"
            elif ratio > benchmark_max:
                status = "Overinvestment"
            else:
                status = "Healthy"
                healthy_count += 1

            benchmark_rows[cost_name] = {
                "monthly_cost": round(amount, 2),
                "share_of_revenue": round(ratio, 4),
                "benchmark_min": benchmark_min,
                "benchmark_max": benchmark_max,
                "status": status,
            }

        total_monthly_costs = sum(monthly_costs.values())
        healthy_ratio = healthy_count / len(monthly_costs)
        return {
            "cost_breakdown": benchmark_rows,
            "total_monthly_costs": round(total_monthly_costs, 2),
            "healthy_cost_ratio": round(healthy_ratio, 2),
        }

    def _calculate_profitability(
        self,
        revenue_metrics: dict[str, Any],
        cost_metrics: dict[str, Any],
        total_initial_investment: float,
    ) -> dict[str, Any]:
        adjusted_revenue = revenue_metrics["adjusted_monthly_revenue"]
        conservative_revenue = revenue_metrics["conservative_revenue"]
        optimistic_revenue = revenue_metrics["optimistic_revenue"]
        total_monthly_costs = cost_metrics["total_monthly_costs"]
        monthly_profit = adjusted_revenue - total_monthly_costs
        profit_margin = 0.0 if adjusted_revenue <= 0 else monthly_profit / adjusted_revenue
        annual_profit = monthly_profit * 12
        break_even_months = None if monthly_profit <= 0 else ceil(total_initial_investment / monthly_profit)
        conservative_profit = conservative_revenue - total_monthly_costs
        optimistic_profit = optimistic_revenue - total_monthly_costs
        conservative_break_even = None if conservative_profit <= 0 else ceil(total_initial_investment / conservative_profit)
        optimistic_break_even = None if optimistic_profit <= 0 else ceil(total_initial_investment / optimistic_profit)

        if monthly_profit <= 0:
            verdict = "Not Viable"
        elif break_even_months is not None and break_even_months <= 24 and profit_margin >= 0.15:
            verdict = "Viable"
        else:
            verdict = "Marginal"

        return {
            "monthly_profit": round(monthly_profit, 2),
            "profit_margin": round(profit_margin, 4),
            "annual_profit_estimate": round(annual_profit, 2),
            "total_initial_investment": round(total_initial_investment, 2),
            "break_even_months": break_even_months,
            "conservative_break_even_months": conservative_break_even,
            "optimistic_break_even_months": optimistic_break_even,
            "viability_verdict": verdict,
        }

    def _generate_diagnostics(
        self,
        inputs: RestaurantInputs,
        demand_score: float,
        execution_breakdown: dict[str, dict[str, float]],
        cost_metrics: dict[str, Any],
        profitability: dict[str, Any],
    ) -> dict[str, Any]:
        marketing_score = execution_breakdown["marketing_discovery"]["block_score"]
        operations_score = execution_breakdown["operations_hygiene"]["block_score"]
        customer_score = execution_breakdown["customer_performance"]["block_score"]

        flags = []
        if marketing_score < 5:
            flags.append("Weak marketing presence - critical gap.")
        elif marketing_score < 8:
            flags.append("Moderate marketing - room to grow through campaigns and partnerships.")
        else:
            flags.append("Strong marketing presence.")

        if inputs.delivery_platform_revenue_share > 0.5:
            flags.append("High delivery dependency - margin risk.")
        elif inputs.delivery_platform_revenue_share > 0.3:
            flags.append("Moderate delivery dependency - monitor aggregator reliance.")

        if inputs.repeat_customer_rate < 0.2:
            flags.append("Very low repeat customer rate - loyalty risk.")
        elif inputs.repeat_customer_rate < 0.4:
            flags.append("Below-average customer retention - loyalty programs recommended.")

        if demand_score < 6:
            flags.append("Weak location and demand fit - reconsider concept or positioning.")
        elif demand_score < 8:
            flags.append("Average location score - differentiation is needed.")
        else:
            flags.append("Strong location and demand fundamentals.")

        if inputs.food_rating < 3:
            flags.append("Low food rating - immediate menu and quality intervention needed.")
        elif inputs.food_rating < 4:
            flags.append("Average food rating - improve top dishes and feedback loops.")

        if operations_score < 5:
            flags.append("Operational standards below acceptable levels.")
        elif operations_score < 8:
            flags.append("Operational gaps present - hygiene and system improvements needed.")

        if inputs.food_wastage_rate >= 0.15:
            flags.append("High food wastage - direct impact on profitability.")
        elif inputs.food_wastage_rate >= 0.05:
            flags.append("Moderate food wastage - optimize prep and portion control.")

        if inputs.average_service_time_minutes >= 35:
            flags.append("Slow service - customer satisfaction risk.")
        elif inputs.average_service_time_minutes >= 20:
            flags.append("Average service time - streamline kitchen flow.")

        if cost_metrics["cost_breakdown"]["rent"]["share_of_revenue"] > 0.15:
            flags.append("Rent exceeds 15% of revenue - potentially unsustainable.")

        marketing_share = cost_metrics["cost_breakdown"]["marketing"]["share_of_revenue"]
        if marketing_share < 0.03:
            flags.append("Marketing spend below 3% of revenue - insufficient for growth.")

        narratives = {
            "concept_strength": (
                f"Strong concept-market fit in {inputs.area_name} for {inputs.target_segment}."
                if demand_score >= 7
                else f"Concept needs refinement because demand score is only {demand_score:.1f}."
            ),
            "execution_health": (
                "Good execution readiness - operations and marketing are above standard."
                if marketing_score >= 7 and operations_score >= 7 and customer_score >= 7
                else "Execution gaps remain in marketing, operations, or customer performance."
            ),
            "financial_health": (
                f"Profitable at current structure - break-even in {profitability['break_even_months']} months."
                if profitability["monthly_profit"] > 0 and profitability["break_even_months"] is not None
                else "Loss-making at current structure - cost restructuring required."
            ),
        }

        return {
            "risk_flags": flags,
            "narratives": narratives,
        }

    def _food_quality_score(self, rating: float) -> int:
        if rating < 2:
            return 2
        if rating < 3.5:
            return 5
        if rating <= 4.5:
            return 8
        return 10

    def _price_market_fit_score(self, target_segment: str, average_spend: float) -> int:
        if target_segment == "Premium":
            return 9 if average_spend >= 600 else 7 if average_spend >= 400 else 5
        if target_segment == "Families":
            return 9 if average_spend <= 400 else 7 if average_spend <= 600 else 5
        if target_segment == "Gen Z-Students":
            return 9 if average_spend <= 250 else 7 if average_spend <= 400 else 5
        if target_segment == "Working Professionals":
            return 8 if average_spend <= 500 else 6
        return 7

    def _dietary_fit_score(self, dietary_offering: str) -> int:
        return {
            "Jain-Friendly": 10,
            "Vegetarian": 9,
            "Both": 8,
            "Non-Vegetarian": 6,
        }.get(dietary_offering, 5)

    def _concept_alignment_score(self, target_segment: str) -> int:
        return {
            "Families": 7,
            "Premium": 8,
            "Gen Z-Students": 7,
            "Working Professionals": 7,
            "Groups": 7,
        }.get(target_segment, 7)

    def _service_model_fit_score(self, focus: str) -> int:
        return {"Dine-in": 8, "Hybrid": 9, "Delivery-First": 6}.get(focus, 6)

    def _delivery_dependency_score(self, share: float) -> int:
        if share < 0.1:
            return 10
        if share <= 0.3:
            return 8
        if share <= 0.5:
            return 6
        return 4

    def _wait_time_score(self, minutes: float) -> int:
        if minutes < 10:
            return 10
        if minutes <= 30:
            return 7
        return 4

    def _cleanliness_score(self, frequency: str) -> int:
        return {"Multiple times daily": 10, "Daily": 7, "Weekly": 4}.get(frequency, 4)

    def _pest_control_score(self, value: str) -> int:
        return 10 if value == "Yes" else 3

    def _inventory_score(self, system: str) -> int:
        return {"Digital": 10, "Manual": 7, "None": 4}.get(system, 4)

    def _wastage_score(self, rate: float) -> int:
        if rate < 0.05:
            return 10
        if rate < 0.1:
            return 8
        if rate < 0.2:
            return 5
        return 2

    def _repeat_customer_score(self, rate: float) -> int:
        if rate >= 0.6:
            return 10
        if rate >= 0.4:
            return 8
        if rate >= 0.25:
            return 6
        if rate >= 0.1:
            return 4
        return 2

    def _feedback_score(self, feedback_handling: str) -> int:
        return {"Active": 10, "Passive": 6, "None": 3}.get(feedback_handling, 3)

    def _service_time_score(self, minutes: float) -> int:
        if minutes < 15:
            return 10
        if minutes < 25:
            return 8
        if minutes < 40:
            return 6
        if minutes < 60:
            return 4
        return 2

    def _grade_label(self, score: float) -> str:
        if score >= 8.5:
            return "A+"
        if score >= 7:
            return "A"
        if score >= 6:
            return "B"
        if score >= 5:
            return "C"
        return "D"

    def _revenue_multiplier(self, score: float) -> float:
        if score >= 8.5:
            return 1.2
        if score >= 7:
            return 1.1
        if score >= 6:
            return 1.0
        if score >= 5:
            return 0.85
        return 0.7

    def _total_initial_investment(self, inputs: RestaurantInputs) -> float:
        return (
            inputs.interior_ambience_setup
            + inputs.kitchen_equipment_setup
            + inputs.furniture_fixtures
            + inputs.licensing_compliance
            + inputs.technology_setup
            + inputs.working_capital_reserve
            + inputs.other_setup_costs
        )
