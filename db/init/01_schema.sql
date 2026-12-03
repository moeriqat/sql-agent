-- Customer Table Creation
CREATE TABLE customers(
	customer_id UUID PRIMARY KEY,
	customer_unique_id UUID NOT NULL,
	customer_zip_code_prefix TEXT NOT NULL,
	customer_city TEXT NOT NULL,
	customer_state CHAR(2) NOT NULL
);

-- Sellers table creation
-- "seller_id","seller_zip_code_prefix","seller_city","seller_state"
CREATE TABLE sellers(
	seller_id UUID PRIMARY KEY,
	seller_zip_code_prefix TEXT NOT NULL,
	seller_city TEXT NOT NULL,
	seller_state CHAR(2) NOT NULL
);


-- Geolocation Table 
--"geolocation_zip_code_prefix","geolocation_lat","geolocation_lng","geolocation_city","geolocation_state"
CREATE TABLE geolocations(
	geolocation_zip_code_prefix TEXT NOT NULL,
	geolocation_lat DOUBLE PRECISION NOT NULL,
	geolocation_lng DOUBLE PRECISION NOT NULL,
	geolocation_city TEXT NOT NULL,
	geolocation_state CHAR(2) NOT NULL
);


-- production translation table
-- product_category_name,product_category_name_english
CREATE TABLE category_translation(
	product_category_name TEXT PRIMARY KEY NOT NULL,
	product_category_name_english TEXT NOT NULL
);


-- "product_id","product_category_name","product_name_lenght","product_description_lenght","product_photos_qty","product_weight_g","product_length_cm","product_height_cm","product_width_cm"

CREATE TABLE products(
	product_id UUID PRIMARY KEY,
	product_category_name TEXT,
	product_name_lenght INTEGER,
	product_description_lenght INTEGER
	product_photos_qty INTEGER,
	product_weight_g INTEGER,
	product_length_cm INTEGER,
	product_height_cm INTEGER,
	product_width_cm INTEGER
);



