import unittest
import json
import os
import io
from app import app, init_db, seed_db

class TestKisanConnect(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        init_db()
        seed_db()
        cls.client = app.test_client()

    def test_01_home_page(self):
        res = self.client.get('/')
        self.assertEqual(res.status_code, 200)
        self.assertIn(b"Kisan Connect", res.data)
        self.assertIn(b"Direct Agricultural Marketplace", res.data)

    def test_02_farmer_login(self):
        res = self.client.post('/api/auth/login', json={
            "phone": "9876543210",
            "password": "kisan123"
        })
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertIn("token", data)
        self.assertEqual(data["user"]["name"], "Ramesh Patel")
        TestKisanConnect.farmer_token = data["token"]

    def test_03_buyer_login(self):
        res = self.client.post('/api/auth/login', json={
            "phone": "9123456789",
            "password": "buyer123"
        })
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertIn("token", data)
        self.assertEqual(data["user"]["role"], "buyer")
        TestKisanConnect.buyer_token = data["token"]

    def test_04_user_registration(self):
        res = self.client.post('/api/auth/register', json={
            "name": "Manjit Kaur",
            "phone": "9988776655",
            "password": "password123",
            "role": "farmer",
            "location": "Bhatinda, Punjab"
        })
        # 201 or 409 if already run
        self.assertIn(res.status_code, [201, 409])

    def test_05_list_crops(self):
        res = self.client.get('/api/crops')
        self.assertEqual(res.status_code, 200)
        crops = res.get_json()
        self.assertGreaterEqual(len(crops), 1)

    def test_06_add_update_crop(self):
        # Add new crop listing
        res = self.client.post('/api/crops', 
            data={
                "crop_name": "Organic Black Mustard",
                "category": "Oilseeds",
                "quantity": "50",
                "price": "5400",
                "location": "Bhatinda, Punjab",
                "description": "Tested high oil yield variety."
            },
            headers={"Authorization": f"Bearer {TestKisanConnect.farmer_token}"}
        )
        self.assertEqual(res.status_code, 201)
        data = res.get_json()
        crop_id = data["crop_id"]

        res_put = self.client.put(f'/api/crops/{crop_id}',
            json={"price": 5500, "quantity": 48, "status": "Active"},
            headers={"Authorization": f"Bearer {TestKisanConnect.farmer_token}"}
        )
        self.assertEqual(res_put.status_code, 200)

        # Clean up test crop so it does not persist duplicates in the database
        res_del = self.client.delete(f'/api/crops/{crop_id}',
            headers={"Authorization": f"Bearer {TestKisanConnect.farmer_token}"}
        )
        self.assertEqual(res_del.status_code, 200)

    def test_07_marketplace_search(self):
        res = self.client.get('/api/marketplace?category=Grains')
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertIn("results", data)
        self.assertGreaterEqual(data["count"], 1)

    def test_08_inquiries(self):
        crops_res = self.client.get('/api/crops?my_listings=true',
            headers={"Authorization": f"Bearer {TestKisanConnect.farmer_token}"}
        )
        farmer_crops = crops_res.get_json()
        target_crop_id = farmer_crops[0]["id"] if farmer_crops else 1

        res = self.client.post('/api/inquiries', json={
            "crop_id": target_crop_id,
            "buyer_name": "Delhi Agro Exporters",
            "buyer_phone": "9811122233",
            "message": "We need 500 kg shipped to Azadpur mandi."
        })
        self.assertEqual(res.status_code, 201)

        # Farmer checks inquiries
        res_get = self.client.get('/api/inquiries',
            headers={"Authorization": f"Bearer {TestKisanConnect.farmer_token}"}
        )
        self.assertEqual(res_get.status_code, 200)
        inquiries = res_get.get_json()
        self.assertGreaterEqual(len(inquiries), 1)

    def test_09_weather_advisory(self):
        res = self.client.get('/api/weather?location=Karnal, Haryana')
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertIn("temperature", data)
        self.assertIn("advisories", data)
        self.assertGreater(len(data["advisories"]), 0)

    def test_10_mandi_prices(self):
        res = self.client.get('/api/mandi?crop=Wheat')
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertIn("prices", data)
        self.assertGreaterEqual(len(data["prices"]), 1)

    def test_11_disease_detection_sample(self):
        res = self.client.post('/api/disease/detect', data={
            "sample_name": "sample_early_blight.jpg",
            "crop_hint": "Tomato"
        })
        self.assertEqual(res.status_code, 200)
        diag = res.get_json()
        self.assertIn("disease", diag)
        self.assertIn("organic_remedy", diag)
        self.assertIn("chemical_remedy", diag)
        self.assertGreater(diag["confidence"], 50)

    def test_12_schemes(self):
        res = self.client.get('/api/schemes')
        self.assertEqual(res.status_code, 200)
        schemes = res.get_json()
        self.assertGreaterEqual(len(schemes), 4)

    def test_13_chatbot(self):
        res = self.client.post('/api/chatbot/ask', json={
            "message": "What is the recommended urea dosage?"
        })
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertIn("reply", data)
        self.assertIn("Urea", data["reply"])

    def test_14_stats(self):
        res = self.client.get('/api/stats')
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertIn("active_crops", data)
        self.assertIn("registered_farmers", data)

    def test_15_market_intelligence(self):
        res = self.client.get('/api/market-intelligence?crop=Wheat&distance_km=30&quantity=50')
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertIn("channels", data)
        self.assertIn("quality_specs", data)
        self.assertGreaterEqual(len(data["channels"]), 2)
        # Check net price calculation exists
        first_ch = data["channels"][0]
        self.assertIn("net_price", first_ch)
        self.assertIn("calculated_freight", first_ch)

    def test_16_buyer_demands(self):
        res = self.client.get('/api/buyer-demands?crop=Wheat')
        self.assertEqual(res.status_code, 200)
        demands = res.get_json()
        self.assertGreaterEqual(len(demands), 1)
        self.assertIn("moisture_max_pct", demands[0])

        # Commit to demand
        res_commit = self.client.post('/api/buyer-demands/commit', json={
            "demand_id": demands[0]["id"],
            "farmer_name": "Ramesh Patel",
            "farmer_phone": "9876543210",
            "quantity": 50
        })
        self.assertEqual(res_commit.status_code, 200)

    def test_17_fpo_pools(self):
        res = self.client.get('/api/fpo-pools')
        self.assertEqual(res.status_code, 200)
        pools = res.get_json()
        self.assertGreaterEqual(len(pools), 1)
        self.assertIn("progress_pct", pools[0])

        # Join pool
        pool_id = pools[0]["id"]
        res_join = self.client.post('/api/fpo-pools/join', json={
            "pool_id": pool_id,
            "farmer_name": "Balwinder Singh",
            "farmer_phone": "9812300000",
            "quantity": 10
        })
        self.assertEqual(res_join.status_code, 200)

    def test_18_storage_facilities(self):
        res = self.client.get('/api/storage-facilities')
        self.assertEqual(res.status_code, 200)
        facilities = res.get_json()
        self.assertGreaterEqual(len(facilities), 2)
        self.assertIn("pledge_loan_pct", facilities[0])

    def test_19_distress_sale_calc(self):
        res = self.client.get('/api/distress-sale-calc?quantity=100&harvest_price=2250&expected_price=2550')
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertIn("immediate_liquidity_via_enwr_loan", data)
        self.assertIn("net_gain_by_storing", data)
        self.assertGreater(data["net_gain_by_storing"], 0)

    def test_20_openapi_spec(self):
        res = self.client.get('/openapi.json')
        self.assertEqual(res.status_code, 200)
        spec = res.get_json()
        self.assertEqual(spec["openapi"], "3.0.3")
        self.assertIn("/api/market-intelligence", spec["paths"])
        self.assertIn("/api/mandi", spec["paths"])

    def test_21_llms_txt(self):
        res = self.client.get('/llms.txt')
        self.assertEqual(res.status_code, 200)
        content = res.data.decode('utf-8')
        self.assertIn("Kisan Connect", content)
        self.assertIn("/api/market-intelligence", content)
        self.assertIn("DG-01", content)
        self.assertIn("version: 1.0.4", content)

    def test_22_ai_plugin_manifest(self):
        res = self.client.get('/.well-known/ai-plugin.json')
        self.assertEqual(res.status_code, 200)
        manifest = res.get_json()
        self.assertIn("schema_version", manifest)
        self.assertIn("kisan_connect", manifest["name_for_model"])

    def test_23_ai_tools_schema(self):
        res = self.client.get('/api/tools')
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertIn("tools", data)
        self.assertGreaterEqual(len(data["tools"]), 5)

    def test_24_swagger_docs(self):
        res = self.client.get('/docs')
        self.assertEqual(res.status_code, 200)
        self.assertIn("swagger-ui", res.data.decode('utf-8'))

    def test_25_llms_full_txt(self):
        res = self.client.get('/llms-full.txt')
        self.assertEqual(res.status_code, 200)
        content = res.data.decode('utf-8')
        self.assertIn("Dayton Guidelines", content)
        self.assertIn("DG-01", content)
        self.assertIn("version: 1.0.4", content)

    def test_26_schemes_and_tamil_nadu(self):
        # Test Administrative, Technical, and Legal schemes
        res_adm = self.client.get('/api/schemes?category=Administrative')
        self.assertEqual(res_adm.status_code, 200)
        self.assertGreaterEqual(len(res_adm.get_json()), 1)

        res_tec = self.client.get('/api/schemes?category=Technical')
        self.assertEqual(res_tec.status_code, 200)
        self.assertGreaterEqual(len(res_tec.get_json()), 2)

        res_leg = self.client.get('/api/schemes?category=Legal')
        self.assertEqual(res_leg.status_code, 200)
        self.assertGreaterEqual(len(res_leg.get_json()), 2)

        # Test Tamil Nadu Mandi data
        res_tn = self.client.get('/api/mandi?state=Tamil%20Nadu')
        self.assertEqual(res_tn.status_code, 200)
        self.assertGreaterEqual(len(res_tn.get_json()["prices"]), 2)

    def test_27_export_demands(self):
        res = self.client.get('/api/exports/demands')
        self.assertEqual(res.status_code, 200)
        demands = res.get_json()
        self.assertGreaterEqual(len(demands), 3)
        self.assertTrue(any("Al-Dahra" in d["buyer_company"] for d in demands))

    def test_28_fpo_export_lots_and_join(self):
        res = self.client.get('/api/fpo-exports/lots')
        self.assertEqual(res.status_code, 200)
        lots = res.get_json()
        self.assertGreaterEqual(len(lots), 3)
        self.assertIn("export_price_per_kg", lots[0])
        self.assertIn("fill_percentage", lots[0])

        # Test joining an FPO export container
        commit_res = self.client.post('/api/fpo-exports/join', json={
            "lot_id": lots[0]["id"],
            "farmer_name": "Test Exporter Farmer",
            "farmer_phone": "9840998877",
            "village_district": "Trichy, Tamil Nadu",
            "quantity_kg": 500
        })
        self.assertEqual(commit_res.status_code, 200)
        data = commit_res.get_json()
        self.assertIn("batch_trace_id", data)
        self.assertGreaterEqual(data["projected_payout_inr"], 1000)

    def test_29_export_csv_downloads(self):
        # Test Mandi CSV download
        res_mandi = self.client.get('/api/export/mandi-csv')
        self.assertEqual(res_mandi.status_code, 200)
        self.assertEqual(res_mandi.mimetype, "text/csv")
        self.assertIn("Commodity,Category,State", res_mandi.data.decode('utf-8'))

        # Test FPO Manifest CSV download
        res_fpo = self.client.get('/api/export/fpo-manifest-csv')
        self.assertEqual(res_fpo.status_code, 200)
        self.assertEqual(res_fpo.mimetype, "text/csv")
        self.assertIn("Batch Trace ID,FPO Name", res_fpo.data.decode('utf-8'))

if __name__ == '__main__':
    unittest.main(verbosity=2)
