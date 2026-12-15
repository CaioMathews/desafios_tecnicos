SELECT
    trips.payment_type,
    COALESCE(payments.payment_description, 'Sem referência') AS payment_description,
    COUNT(*) AS total_trips
FROM silver.yellow_taxi_trips AS trips
LEFT JOIN silver.ref_payment_type AS payments
    ON trips.payment_type = payments.payment_type
GROUP BY
    trips.payment_type,
    payments.payment_description
ORDER BY
    total_trips DESC,
    trips.payment_type;
