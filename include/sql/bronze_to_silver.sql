
USE ecommerce
GO

SET XACT_ABORT ON

BEGIN TRY

    BEGIN TRANSACTION

    -- Clear previous Silver data
    TRUNCATE TABLE silver.products

    -- Load cleaned data from Bronze into Silver
    INSERT INTO silver.products (
        product_id,
        product_name,
        category,
        price,
        discount_percentage,
        rating,
        stock_quantity,
        brand,
        sku,
        availability_status
    )
    SELECT
        id,
        NULLIF(LTRIM(RTRIM(title)), ''),
        NULLIF(LTRIM(RTRIM(category)), ''),
        price,
        discountPercentage,
        rating,
        stock,
        NULLIF(LTRIM(RTRIM(brand)), ''),
        NULLIF(LTRIM(RTRIM(sku)), ''),
        NULLIF(LTRIM(RTRIM(availabilityStatus)), '')
    FROM bronze.products_raw
    WHERE
        id IS NOT NULL
        AND NULLIF(LTRIM(RTRIM(title)), '') IS NOT NULL
        AND price IS NOT NULL

    COMMIT TRANSACTION

    PRINT 'Bronze to Silver transformation completed successfully'

END TRY

BEGIN CATCH

    IF @@TRANCOUNT > 0
        ROLLBACK TRANSACTION

    PRINT 'Bronze to Silver transformation failed'

    ;THROW;

END CATCH
GO
