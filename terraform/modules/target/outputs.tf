output "topic_id" {
  value = oci_ons_notification_topic.cloud_guard.id
}

output "test_surface" {
  value = {
    target_type        = oci_cloud_guard_target.subtree.target_resource_type
    target_resource    = oci_cloud_guard_target.subtree.target_resource_id
    detector_attached  = one([for d in oci_cloud_guard_target.subtree.target_detector_recipes : d.detector_recipe_id]) == var.detector_recipe_id
    responder_attached = one([for r in oci_cloud_guard_target.subtree.target_responder_recipes : r.responder_recipe_id]) == var.responder_recipe_id
    rule_enabled       = oci_events_rule.cloud_guard_problem.is_enabled
    action_is_ons      = one([for a in oci_events_rule.cloud_guard_problem.actions[0].action : a.action_type]) == "ONS"
    dest_is_topic      = one([for a in oci_events_rule.cloud_guard_problem.actions[0].action : a.topic_id]) == oci_ons_notification_topic.cloud_guard.id
  }
}
