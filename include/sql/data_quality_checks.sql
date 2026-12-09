
USE ecommerce
GO

SET XACT_ABORT ON

-- Check 1: NULL values in important columns
IF EXISTS (
    SELECT 1
    FROM silver.products
    WHERE product_id IS NULL
        OR product_name IS NULL
        OR price IS NULL
)
BEGIN
    THROW 50001, 'Data Quality Failed: NULL values found', 1
END


-- Check 2: Duplicate product IDs
IF EXISTS (
    SELECT product_id
    FROM silver.products
    GROUP BY product_id
    HAVING COUNT(*) > 1
)
BEGIN
    THROW 50002, 'Data Quality Failed: Duplicate product IDs found', 1
END


-- Check 3: Negative prices
IF EXISTS (
    SELECT 1
    FROM silver.products
    WHERE price < 0
)
BEGIN
    THROW 50003, 'Data Quality Failed: Negative prices found', 1
END


-- Check 4: Gold validation
IF (
    SELECT COALESCE(SUM(total_products), 0)
    FROM gold.category_summary
) <> (
    SELECT COUNT(*)
    FROM silver.products
    WHERE category IS NOT NULL
)
BEGIN
    THROW 50004, 'Data Quality Failed: Gold product count does not match Silver', 1
END


PRINT 'All Data Quality Checks Passed Successfully'
