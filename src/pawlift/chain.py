from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ReferralResult:
    pet_id: str
    base_donation_usd: float
    friend_bonus_days_food: float
    trust_multiplier: float
    effective_meal_days: float
    flagged_reason: str | None


def evaluate_referral_chain(
    pet_id: str,
    donation_usd: float = 2.0,
    friend_contributed: bool = False,
    clicks_per_minute: float = 1.0,
    unique_referrers_ratio: float = 1.0,
    already_claimed_code: bool = False,
    meal_days_per_dollar: float = 0.4,
) -> ReferralResult:
    """Simüle edilmiş 2$ bağış + arkadaş eşleşmesi zincirini ve basit guardrails'i hesaplar."""
    if donation_usd < 0:
        raise ValueError("donation_usd cannot be negative.")

    if already_claimed_code:
        return ReferralResult(
            pet_id=pet_id,
            base_donation_usd=donation_usd,
            friend_bonus_days_food=0.0,
            trust_multiplier=0.0,
            effective_meal_days=0.0,
            flagged_reason="duplicate_code",
        )

    rate_ok = clicks_per_minute <= 5.0
    ratio_ok = unique_referrers_ratio >= 0.5
    trust = 1.0 if (rate_ok and ratio_ok) else (0.35 if rate_ok else 0.0)

    reason = None
    if not rate_ok:
        reason = "rate_spike_dampened"
    elif not ratio_ok:
        reason = "low_referrer_diversity"

    base_days = donation_usd * meal_days_per_dollar
    friend_bonus = 2.0 if (friend_contributed and trust > 0) else 0.0
    effective_days = (base_days + friend_bonus) * trust

    return ReferralResult(
        pet_id=pet_id,
        base_donation_usd=donation_usd,
        friend_bonus_days_food=round(friend_bonus, 2),
        trust_multiplier=trust,
        effective_meal_days=round(effective_days, 2),
        flagged_reason=reason,
    )
