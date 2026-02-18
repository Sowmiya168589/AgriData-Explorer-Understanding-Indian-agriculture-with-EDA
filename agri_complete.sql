/* ==========================================
   AgriData Explorer - Complete SQL Layer
   ========================================== */

-- ========== ANALYTICS QUERIES ==========

SELECT crop,
       SUM(production) AS total_production
FROM agriculture_data
GROUP BY crop
ORDER BY total_production DESC;


SELECT state_name,
       SUM(production) AS total_rice_production
FROM agriculture_data
WHERE crop = 'Rice'
GROUP BY state_name
ORDER BY total_rice_production DESC;


-- ========== POWER BI VIEWS ==========

CREATE OR REPLACE VIEW vw_crop_summary AS
SELECT crop,
       SUM(area) AS total_area,
       SUM(production) AS total_production,
       AVG(yield_value) AS avg_yield
FROM agriculture_data
GROUP BY crop;


CREATE OR REPLACE VIEW vw_yearly_trend AS
SELECT year,
       SUM(production) AS total_production
FROM agriculture_data
GROUP BY year;