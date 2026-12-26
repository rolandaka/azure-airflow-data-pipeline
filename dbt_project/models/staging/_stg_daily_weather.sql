with source as (
	select * from {{ source('raw', 'daily_weather') }}
),

cleaned as (
	select
	        -- Surrogate key for the city + date grain
		md5(cast(city_id as text) || '-' || cast(weather_date as text)) as weather_sk,


		-- Identifiers and Attributes
		cast(city_id as integer) as city_id,
		trim(city_name) as city_name,
		cast(latitude as numeric(9, 4)) as latitude,
		cast(longitude as numeric(9, 4)) as longitude,


		-- Date and Timestamps
		cast(weather_date as date) as weather_date,
		cast(ingested_at_utc as timestamp with time zone) as ingested_at_utc,


		-- Weather Measurements
		cast(temp_max_c as numeric(5, 2)) as temp_max_c,
		cast(temp_min_c as numeric(5, 2)) as temp_min_c,
		cast(temp_max_c - temp_min_c as numeric(5, 2)) as temp_range_c,
		cast(precipitation_mm as numeric(6, 2)) as precipitation_mm,
		cast(wind_speed_max_kmh as numeric(6, 2)) as wind_speed_max_kmh

	from source
)

select * from cleaned
