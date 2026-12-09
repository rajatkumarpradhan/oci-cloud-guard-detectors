output "detector_recipe_id" {
  value = oci_cloud_guard_detector_recipe.baseline.id
}

output "responder_recipe_id" {
  value = oci_cloud_guard_responder_recipe.baseline.id
}

output "test_surface" {
  value = {
    detector_name  = oci_cloud_guard_detector_recipe.baseline.display_name
    responder_name = oci_cloud_guard_responder_recipe.baseline.display_name
    paired         = oci_cloud_guard_responder_recipe.baseline.source_responder_recipe_id == oci_cloud_guard_detector_recipe.baseline.id
  }
}
