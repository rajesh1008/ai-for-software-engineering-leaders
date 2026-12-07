import unittest
from model_gateway_idp_lab import GatewayRequest, route_model_request, run_reference_scenario


class TestModelGatewayIdpLab(unittest.TestCase):
    def test_regulated_data_pinned_to_sovereign_cluster(self):
        out = run_reference_scenario()["regulated"]
        self.assertTrue(out["admitted"])
        self.assertEqual(out["route"], "sovereign-eu-vllm-cluster")

    def test_quota_exceeded_refused(self):
        out = run_reference_scenario()["quota_hit"]
        self.assertFalse(out["admitted"])
        self.assertEqual(out["reason"], "TENANT_QUOTA_EXCEEDED")


if __name__ == "__main__":
    unittest.main()
