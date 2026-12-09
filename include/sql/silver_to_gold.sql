USE ecommerce
GO

SET XACT_ABORT ON

BEGIN TRY

    BEGIN TRANSACTION

    -- Clear previous Gold data
    TRUNCATE TABLE gold.category_summary

    -- Load aggregated data from Silver into Gold
    INSERT INTO gold.category_summary (
        category,
        total_products,
        average_price,
        min_price,
        max_price,
        total_stock,
        average_rating
    )
    SELECT
        category,
        COUNT(product_id),
        AVG(price),
        MIN(price),
        MAX(price),
        SUM(stock_quantity),
        AVG(rating)
    FROM silver.products
    WHERE category IS NOT NULL
    GROUP BY category

    COMMIT TRANSACTION

    PRINT 'Silver to Gold transformation completed successfully'

END TRY

BEGIN CATCH

    IF @@TRANCOUNT > 0
        ROLLBACK TRANSACTION

    PRINT 'Silver to Gold transformation failed'

    ;THROW;

END CATCH
GO