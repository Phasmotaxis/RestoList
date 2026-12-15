-- Seed Data: Featured Filipino Partner Restaurants (Indang, Cavite trail)
-- Cross-driver compatible (ANSI SQL / MySQL / SQLite) using REPLACE INTO for idempotency.
-- Adds six additional tenant organizations with dining zones, floor-plan tables,
-- full menu catalogs (prices in integer centavos), feature flags, and approved reviews.
-- All pre-existing tenants, users, and fixtures are preserved untouched.

-- 1. Featured partner tenants
REPLACE INTO tenants (id, name, subdomain, is_active) VALUES
('tenant-kokoks-003', 'KOKOKS', 'kokoks', 1),
('tenant-dostres-004', 'Dos Tres', 'dos-tres', 1),
('tenant-kripy-005', 'KripyPapi', 'kripy-papi', 1),
('tenant-kape-006', 'Kape & Pandesal', 'kape-pandesal', 1),
('tenant-ondwings-007', 'On D Wings', 'on-d-wings', 1),
('tenant-samgyup-008', 'Samgyup sa Farm Fresca Indang', 'samgyup-farm', 1);

-- 2. Feature flags (floor plan, inventory ERP, deposits, loyalty enabled)
REPLACE INTO org_feature_flags (id, org_id, flag_name, enabled) VALUES
('ff-kokoks-001', 'tenant-kokoks-003', 'enable_floor_plan', 1),
('ff-kokoks-002', 'tenant-kokoks-003', 'enable_inventory_erp', 1),
('ff-kokoks-003', 'tenant-kokoks-003', 'enable_deposits', 1),
('ff-kokoks-004', 'tenant-kokoks-003', 'enable_loyalty', 1),
('ff-dostres-001', 'tenant-dostres-004', 'enable_floor_plan', 1),
('ff-dostres-002', 'tenant-dostres-004', 'enable_inventory_erp', 1),
('ff-dostres-003', 'tenant-dostres-004', 'enable_deposits', 1),
('ff-dostres-004', 'tenant-dostres-004', 'enable_loyalty', 1),
('ff-kripy-001', 'tenant-kripy-005', 'enable_floor_plan', 1),
('ff-kripy-002', 'tenant-kripy-005', 'enable_inventory_erp', 1),
('ff-kripy-003', 'tenant-kripy-005', 'enable_deposits', 1),
('ff-kripy-004', 'tenant-kripy-005', 'enable_loyalty', 1),
('ff-kape-001', 'tenant-kape-006', 'enable_floor_plan', 1),
('ff-kape-002', 'tenant-kape-006', 'enable_inventory_erp', 1),
('ff-kape-003', 'tenant-kape-006', 'enable_deposits', 1),
('ff-kape-004', 'tenant-kape-006', 'enable_loyalty', 1),
('ff-ondwings-001', 'tenant-ondwings-007', 'enable_floor_plan', 1),
('ff-ondwings-002', 'tenant-ondwings-007', 'enable_inventory_erp', 1),
('ff-ondwings-003', 'tenant-ondwings-007', 'enable_deposits', 1),
('ff-ondwings-004', 'tenant-ondwings-007', 'enable_loyalty', 1),
('ff-samgyup-001', 'tenant-samgyup-008', 'enable_floor_plan', 1),
('ff-samgyup-002', 'tenant-samgyup-008', 'enable_inventory_erp', 1),
('ff-samgyup-003', 'tenant-samgyup-008', 'enable_deposits', 1),
('ff-samgyup-004', 'tenant-samgyup-008', 'enable_loyalty', 1);

-- 3. Dining zones (Main Dining Hall + Garden Terrace per partner)
REPLACE INTO dining_zones (id, org_id, name, capacity) VALUES
('zone-kok-main', 'tenant-kokoks-003', 'Inasal Main Hall', 30),
('zone-kok-terrace', 'tenant-kokoks-003', 'Kanto Terrace', 16),
('zone-dt-main', 'tenant-dostres-004', 'Kusina Main Hall', 30),
('zone-dt-terrace', 'tenant-dostres-004', 'Sampaguita Terrace', 16),
('zone-kp-main', 'tenant-kripy-005', 'Lechon House Main Hall', 30),
('zone-kp-terrace', 'tenant-kripy-005', 'Kusina Terrace', 16),
('zone-kpnd-main', 'tenant-kape-006', 'Kapehouse Main Floor', 24),
('zone-kpnd-terrace', 'tenant-kape-006', 'Patisserie Corner', 12),
('zone-odw-main', 'tenant-ondwings-007', 'Wings Arena Main Hall', 34),
('zone-odw-terrace', 'tenant-ondwings-007', 'Beer Garden Terrace', 18),
('zone-sg-main', 'tenant-samgyup-008', 'Samgyup Main Hall', 30),
('zone-sg-terrace', 'tenant-samgyup-008', 'Farm Fresh Terrace', 16);

-- 4. Dining tables (12x8 grid coordinates, mix of 2/4/6/8-seat and combinable)
REPLACE INTO dining_tables (id, org_id, zone_id, label, capacity, x_coord, y_coord, is_combinable) VALUES
('tbl-kok-01', 'tenant-kokoks-003', 'zone-kok-main', 'K1', 4, 1, 1, 1),
('tbl-kok-02', 'tenant-kokoks-003', 'zone-kok-main', 'K2', 4, 3, 1, 1),
('tbl-kok-03', 'tenant-kokoks-003', 'zone-kok-main', 'K3', 6, 5, 1, 0),
('tbl-kok-04', 'tenant-kokoks-003', 'zone-kok-terrace', 'KT1', 2, 1, 3, 0),
('tbl-kok-05', 'tenant-kokoks-003', 'zone-kok-terrace', 'KT2', 4, 3, 3, 1),
('tbl-kok-06', 'tenant-kokoks-003', 'zone-kok-terrace', 'KT3', 8, 5, 3, 0),
('tbl-dt-01', 'tenant-dostres-004', 'zone-dt-main', 'D1', 4, 1, 1, 1),
('tbl-dt-02', 'tenant-dostres-004', 'zone-dt-main', 'D2', 4, 3, 1, 1),
('tbl-dt-03', 'tenant-dostres-004', 'zone-dt-main', 'D3', 6, 5, 1, 0),
('tbl-dt-04', 'tenant-dostres-004', 'zone-dt-terrace', 'DT1', 2, 1, 3, 0),
('tbl-dt-05', 'tenant-dostres-004', 'zone-dt-terrace', 'DT2', 4, 3, 3, 1),
('tbl-dt-06', 'tenant-dostres-004', 'zone-dt-terrace', 'DT3', 8, 5, 3, 0),
('tbl-kp-01', 'tenant-kripy-005', 'zone-kp-main', 'P1', 4, 1, 1, 1),
('tbl-kp-02', 'tenant-kripy-005', 'zone-kp-main', 'P2', 4, 3, 1, 1),
('tbl-kp-03', 'tenant-kripy-005', 'zone-kp-main', 'P3', 6, 5, 1, 0),
('tbl-kp-04', 'tenant-kripy-005', 'zone-kp-terrace', 'PT1', 2, 1, 3, 0),
('tbl-kp-05', 'tenant-kripy-005', 'zone-kp-terrace', 'PT2', 4, 3, 3, 1),
('tbl-kp-06', 'tenant-kripy-005', 'zone-kp-terrace', 'PT3', 8, 5, 3, 0),
('tbl-kpnd-01', 'tenant-kape-006', 'zone-kpnd-main', 'ND1', 2, 1, 1, 0),
('tbl-kpnd-02', 'tenant-kape-006', 'zone-kpnd-main', 'ND2', 4, 3, 1, 1),
('tbl-kpnd-03', 'tenant-kape-006', 'zone-kpnd-main', 'ND3', 4, 5, 1, 1),
('tbl-kpnd-04', 'tenant-kape-006', 'zone-kpnd-terrace', 'NDT1', 2, 1, 3, 0),
('tbl-kpnd-05', 'tenant-kape-006', 'zone-kpnd-terrace', 'NDT2', 4, 3, 3, 1),
('tbl-kpnd-06', 'tenant-kape-006', 'zone-kpnd-terrace', 'NDT3', 6, 5, 3, 0),
('tbl-odw-01', 'tenant-ondwings-007', 'zone-odw-main', 'W1', 4, 1, 1, 1),
('tbl-odw-02', 'tenant-ondwings-007', 'zone-odw-main', 'W2', 4, 3, 1, 1),
('tbl-odw-03', 'tenant-ondwings-007', 'zone-odw-main', 'W3', 6, 5, 1, 0),
('tbl-odw-04', 'tenant-ondwings-007', 'zone-odw-terrace', 'WT1', 2, 1, 3, 0),
('tbl-odw-05', 'tenant-ondwings-007', 'zone-odw-terrace', 'WT2', 4, 3, 3, 1),
('tbl-odw-06', 'tenant-ondwings-007', 'zone-odw-terrace', 'WT3', 8, 5, 3, 0),
('tbl-sg-01', 'tenant-samgyup-008', 'zone-sg-main', 'S1', 4, 1, 1, 1),
('tbl-sg-02', 'tenant-samgyup-008', 'zone-sg-main', 'S2', 4, 3, 1, 1),
('tbl-sg-03', 'tenant-samgyup-008', 'zone-sg-main', 'S3', 6, 5, 1, 0),
('tbl-sg-04', 'tenant-samgyup-008', 'zone-sg-terrace', 'ST1', 2, 1, 3, 0),
('tbl-sg-05', 'tenant-samgyup-008', 'zone-sg-terrace', 'ST2', 4, 3, 3, 1),
('tbl-sg-06', 'tenant-samgyup-008', 'zone-sg-terrace', 'ST3', 8, 5, 3, 0);

-- 5. Menu items (prices in signed centavos: PHP 220.00 = 22000)
REPLACE INTO menu_items (id, org_id, name, description, price_centavos, is_available, dietary_tags, allergen_tags) VALUES
('menu-kok-001', 'tenant-kokoks-003', 'Chicken Inasal Paa', 'Cavite-style grilled chicken leg quarter basted in annatto, lemongrass, and calamansi-soy glaze', 22000, 1, 'Chicken', 'Soy'),
('menu-kok-002', 'tenant-kokoks-003', 'Chicken Inasal Pecho', 'Tender grilled chicken breast in house inasal marinade with spiced vinegar dip', 25000, 1, 'Chicken', 'Soy'),
('menu-kok-003', 'tenant-kokoks-003', 'Inasal Liempo', 'Char-grilled pork belly inasal-style over hot coals, served with java rice', 28000, 1, 'Pork', 'Soy'),
('menu-kok-004', 'tenant-kokoks-003', 'Java Rice', 'Garlic-fried rice cooked with java (flame-of-the-forest) leaves', 5500, 1, 'Vegetarian', 'None'),
('menu-kok-005', 'tenant-kokoks-003', 'Chicken Isaw', 'Grilled chicken intestines skewers with smoky barbecue basting', 9000, 1, 'Chicken', 'Soy'),
('menu-dt-001', 'tenant-dostres-004', 'Pork Sinigang', 'Sour tamarind broth with pork ribs, kangkong, radish, and string beans', 22000, 1, 'Pork', 'Fish Sauce'),
('menu-dt-002', 'tenant-dostres-004', 'Beef Kare-Kare', 'Oxtail and peanut stew with banana blossom, eggplant, and toasted rice', 26000, 1, 'Beef', 'Peanuts'),
('menu-dt-003', 'tenant-dostres-004', 'Chicken Adobo', 'Classic vinegar-braised chicken with garlic, bay leaf, and peppercorns', 19000, 1, 'Chicken', 'Soy'),
('menu-dt-004', 'tenant-dostres-004', 'Pork Menudo', 'Tomato-based pork stew with potatoes, carrots, raisins, and bell peppers', 18000, 1, 'Pork', 'Soy'),
('menu-dt-005', 'tenant-dostres-004', 'Pancit Canton', 'Stir-fried egg noodles with chicken, shrimp, cabbage, and carrots in soy gravy', 15000, 1, 'Chicken, Shrimp', 'Gluten, Shellfish, Soy'),
('menu-kp-001', 'tenant-kripy-005', 'Lechon Kawali', 'Deep-fried pork belly cubes with spiced vinegar and atchara', 25000, 1, 'Pork', 'None'),
('menu-kp-002', 'tenant-kripy-005', 'Lechon Belly', 'Crispy roasted pork belly strips with liver sauce and singkamas', 32000, 1, 'Pork', 'Soy'),
('menu-kp-003', 'tenant-kripy-005', 'Classic Cebu Lechon', 'Whole-roasted suckling pig with crackling skin, served by the kilo', 35000, 1, 'Pork', 'None'),
('menu-kp-004', 'tenant-kripy-005', 'Lechon Sisig', 'Sizzling minced lechon with egg, calamansi, and spicy soy-calamansi sauce', 22000, 1, 'Pork, Egg', 'Soy, Egg'),
('menu-kp-005', 'tenant-kripy-005', 'Lechon Rice Meal', 'Two pieces of crispy lechon belly over garlic rice with pickled papaya', 18000, 1, 'Pork', 'None'),
('menu-kpnd-001', 'tenant-kape-006', 'Classic Pandesal', 'Fresh-baked crusty bread roll, best enjoyed warm with butter', 3500, 1, 'Vegetarian', 'Gluten, Dairy'),
('menu-kpnd-002', 'tenant-kape-006', 'Cheese Pandesal', 'Stuffed pandesal roll filled with melted cheddar cheese', 5500, 1, 'Vegetarian', 'Gluten, Dairy'),
('menu-kpnd-003', 'tenant-kape-006', 'Ube Pandesal', 'Sweet ube-flavored pandesal roll with purple yam paste filling', 6000, 1, 'Vegetarian', 'Gluten, Dairy'),
('menu-kpnd-004', 'tenant-kape-006', 'Kapeng Barako', 'Robusta coffee brewed strong, the breakfast staple of Cavite', 7500, 1, 'Vegan, Gluten-Free', 'None'),
('menu-kpnd-005', 'tenant-kape-006', 'Iced Café Latte', 'Espresso with cold milk and ice, lightly sweetened', 11000, 1, 'Vegetarian', 'Dairy'),
('menu-odw-001', 'tenant-ondwings-007', 'Classic Buffalo', 'Fried chicken wings tossed in tangy buffalo hot sauce', 22000, 1, 'Chicken', 'Soy, Dairy'),
('menu-odw-002', 'tenant-ondwings-007', 'Garlic Parmesan', 'Wings tossed in garlic butter, parmesan, and parsley', 24000, 1, 'Chicken', 'Dairy'),
('menu-odw-003', 'tenant-ondwings-007', 'Honey BBQ', 'Sticky honey barbecue glaze with toasted sesame finish', 23000, 1, 'Chicken', 'Soy, Sesame'),
('menu-odw-004', 'tenant-ondwings-007', 'Korean Soy Garlic', 'Gochujang-free sweet soy garlic glaze, Korean street style', 24000, 1, 'Chicken', 'Soy, Sesame'),
('menu-odw-005', 'tenant-ondwings-007', 'Spicy Korean', 'Fiery gochugaru chili glaze with garlic and spring onion', 24000, 1, 'Chicken', 'Soy, Sesame'),
('menu-sg-001', 'tenant-samgyup-008', 'Samgyupsal Set', 'All-you-can-eat Korean BBQ pork belly set with sides and rice', 39900, 1, 'Pork', 'Soy, Sesame'),
('menu-sg-002', 'tenant-samgyup-008', 'Beef Bulgogi', 'Thinly sliced marinated beef grilled tableside with ssam wraps', 42000, 1, 'Beef', 'Soy, Sesame'),
('menu-sg-003', 'tenant-samgyup-008', 'Spicy Pork Bulgogi', 'Pork belly in spicy gochujang marinade, grilled to order', 39000, 1, 'Pork', 'Soy, Sesame'),
('menu-sg-004', 'tenant-samgyup-008', 'Korean Side Dish Set', 'Banchan spread: kimchi, japchae, seasoned spinach, and pickles', 12000, 1, 'Vegetarian', 'Soy, Sesame'),
('menu-sg-005', 'tenant-samgyup-008', 'Kimchi Fried Rice', 'Kimchi fried rice with egg, scallions, and sesame oil', 18000, 1, 'Egg', 'Egg, Soy, Sesame');

-- 6. Approved guest reviews (average ratings track partner scores 4.6-4.8)
REPLACE INTO reviews (id, org_id, reservation_id, customer_id, rating, comment, approved, restaurant_response, response_at) VALUES
('rev-kok-001', 'tenant-kokoks-003', NULL, NULL, 5, 'Best Chicken Inasal paa in Indang! Smoky, juicy, and the java rice is perfect.', 1, 'Salamat! See you again soon at KOKOKS.', '2026-11-28 09:00:00'),
('rev-kok-002', 'tenant-kokoks-003', NULL, NULL, 5, 'The Inasal Liempo is huge and worth every peso. Great value for a big group.', 1, NULL, NULL),
('rev-kok-003', 'tenant-kokoks-003', NULL, NULL, 5, 'Cavite inasal done right. Fast service, generous portions, and affordable prices.', 1, NULL, NULL),
('rev-kok-004', 'tenant-kokoks-003', NULL, NULL, 4, 'Delicious food and friendly staff. Gets crowded on weekends so book ahead.', 1, NULL, NULL),
('rev-dt-001', 'tenant-dostres-004', NULL, NULL, 5, 'Pork Sinigang here is the real deal. Very sour in the best way, super satisfying.', 1, 'Mabuhay! Dos Tres always welcomes you back to the table.', '2026-11-27 14:00:00'),
('rev-dt-002', 'tenant-dostres-004', NULL, NULL, 5, 'Chicken Adobo and Pork Menudo combo is unbeatable home-style cooking.', 1, NULL, NULL),
('rev-dt-003', 'tenant-dostres-004', NULL, NULL, 5, 'Beef Kare-Kare rich and flavorful. A must-try Filipino comfort meal.', 1, NULL, NULL),
('rev-dt-004', 'tenant-dostres-004', NULL, NULL, 5, 'Authentic lutong ulam at carinderia prices. Pancit Canton is a crowd favorite.', 1, NULL, NULL),
('rev-dt-005', 'tenant-dostres-004', NULL, NULL, 4, 'Tasty all around. Slight wait during lunch rush but worth it.', 1, NULL, NULL),
('rev-kp-001', 'tenant-kripy-005', NULL, NULL, 5, 'Lechon Kawali so crispy outside and melt-in-your-mouth inside. Legendary!', 1, 'Maraming salamat! KripyPapi loves feeding happy eaters.', '2026-11-26 18:00:00'),
('rev-kp-002', 'tenant-kripy-005', NULL, NULL, 5, 'The Classic Cebu Lechon was perfect for our family gathering. Skin crackled beautifully.', 1, NULL, NULL),
('rev-kp-003', 'tenant-kripy-005', NULL, NULL, 5, 'Lechon Sisig is an amazing twist. Spicy, savory, and addicting with rice.', 1, NULL, NULL),
('rev-kp-004', 'tenant-kripy-005', NULL, NULL, 4, 'Great lechon and friendly service. Picky eaters in our group all approved.', 1, NULL, NULL),
('rev-kpnd-001', 'tenant-kape-006', NULL, NULL, 5, 'Warm pandesal and Kapeng Barako at sunrise is peak Cavite life. Perfect coffee.', 1, 'Salamat sa piling! Balik kayo ulit sa Kape at Pandesal.', '2026-11-29 06:30:00'),
('rev-kpnd-002', 'tenant-kape-006', NULL, NULL, 5, 'Cheese Pandesal is freshly baked and gooey. Ube Pandesal is a sweet treat.', 1, NULL, NULL),
('rev-kpnd-003', 'tenant-kape-006', NULL, NULL, 5, 'Cozy little kapehouse. The Iced Café Latte is smooth and not too sweet.', 1, NULL, NULL),
('rev-kpnd-004', 'tenant-kape-006', NULL, NULL, 5, 'Best breakfast spot in Indang. Cheap, fast, and always fresh.', 1, NULL, NULL),
('rev-kpnd-005', 'tenant-kape-006', NULL, NULL, 4, 'Reliable morning stop. Could use more seating during rush hour.', 1, NULL, NULL),
('rev-odw-001', 'tenant-ondwings-007', NULL, NULL, 5, 'Garlic Parmesan wings are dangerously good. Crispy skin, flavorful sauce.', 1, 'Sarap! On D Wings sees you again soon.', '2026-11-28 20:00:00'),
('rev-odw-002', 'tenant-ondwings-007', NULL, NULL, 5, 'Honey BBQ wings with ice-cold beer is the best combo. Portions are generous.', 1, NULL, NULL),
('rev-odw-003', 'tenant-ondwings-007', NULL, NULL, 4, 'Solid wings and cold drinks. Spicy Korean is a nice kick.', 1, NULL, NULL),
('rev-odw-004', 'tenant-ondwings-007', NULL, NULL, 4, 'Good value for a wing night out with friends. Service was quick.', 1, NULL, NULL),
('rev-odw-005', 'tenant-ondwings-007', NULL, NULL, 5, 'Korean Soy Garlic wings are my new favorite. Highly recommended!', 1, NULL, NULL),
('rev-sg-001', 'tenant-samgyup-008', NULL, NULL, 5, 'Samgyupsal Set at the farm is such a relaxing experience. Meat quality is top notch.', 1, 'Samgyup sa Farm Fresca thanks you! Book ahead for a farm table.', '2026-11-27 19:00:00'),
('rev-sg-002', 'tenant-samgyup-008', NULL, NULL, 5, 'Beef Bulgogi marinated perfectly. The ssam wraps with fresh lettuce were amazing.', 1, NULL, NULL),
('rev-sg-003', 'tenant-samgyup-008', NULL, NULL, 5, 'Fresh air, fresh food. Kimchi Fried Rice is the perfect ending.', 1, NULL, NULL),
('rev-sg-004', 'tenant-samgyup-008', NULL, NULL, 4, 'Great Korean BBQ experience with a view of the farm. A bit pricey but worth it.', 1, NULL, NULL);

-- 7. Storefront bios + per-tenant party size bounds (online reservations)
UPDATE tenants SET bio = 'Late-night Filipino comfort food — crispy, hearty, and always sharing-sized.' WHERE subdomain = 'kokoks';
UPDATE tenants SET bio = 'Three generations of adobo and silog recipes, cooked the way lola intended.' WHERE subdomain = 'dos-tres';
UPDATE tenants SET bio = 'Korean-style fried chicken and rice bowls — extra crispy, extra sarap.' WHERE subdomain = 'kripy-papi';
UPDATE tenants SET bio = 'Fresh pandesal at dawn, kapeng barako all day — the neighborhood bakery stop.' WHERE subdomain = 'kape-pandesal';
UPDATE tenants SET bio = 'Saucy, spicy, shareable wings — eat messy, leave happy.' WHERE subdomain = 'on-d-wings';
UPDATE tenants SET bio = 'All-you-can-eat Korean BBQ fresh off the grill, garden-side seating.' WHERE subdomain = 'samgyup-farm';
UPDATE tenants SET min_party_size = 1, max_party_size = 8 WHERE subdomain = 'kape-pandesal';
UPDATE tenants SET min_party_size = 1, max_party_size = 10 WHERE subdomain = 'dos-tres';
UPDATE tenants SET min_party_size = 2, max_party_size = 20 WHERE subdomain = 'samgyup-farm';
