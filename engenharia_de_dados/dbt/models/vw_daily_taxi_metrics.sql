WITH daily_totals AS (
    SELECT
        trips.pickup_date,
        COUNT(*) AS total_trips,
        COUNT(*) FILTER (WHERE payments.is_valid_payment) AS paid_trips,
        COALESCE(
            SUM(trips.total_amount::numeric) FILTER (WHERE payments.is_valid_payment),
            0
        ) AS total_paid_amount,
        AVG(trips.trip_distance) AS average_distance
    FROM {{ source('silver', 'yellow_taxi_trips') }} AS trips
    LEFT JOIN {{ source('silver', 'ref_payment_type') }} AS payments
        ON trips.payment_type = payments.payment_type
    WHERE trips.is_valid_trip
    GROUP BY trips.pickup_date
)

SELECT
    pickup_date,
    total_trips,
    total_paid_amount,
    total_paid_amount / NULLIF(paid_trips, 0) AS average_ticket,
    average_distance
FROM daily_totals
