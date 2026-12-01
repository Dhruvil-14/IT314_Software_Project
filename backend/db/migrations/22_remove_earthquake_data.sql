-- =====================================================================
-- DRCH - Migration 22: Remove all leftover earthquake-related data
--
-- Only cyclone, industrial_fire, and urban_flooding are supported.
-- Migration 18 deleted stored EARTHQUAKE alerts from external_alerts,
-- while older databases could still retain October-era EARTHQUAKE rows
-- in incidents, donation_campaigns, safety_content, public_updates,
-- ai_recommendations, source_signals, or earthquake-tagged resources.
--
-- Every statement casts enum columns to ::text so this migration is safe
-- and idempotent on both legacy databases and fresh schemas where
-- 'EARTHQUAKE' is absent from scenario_type.
-- =====================================================================

DELETE FROM external_alerts
WHERE upper(event_type) IN ('EARTHQUAKE', 'SEISMIC', 'TREMOR');

DELETE FROM source_signals
WHERE upper(coalesce(ai_label, '')) = 'EARTHQUAKE'
   OR upper(coalesce(raw_payload->>'event_type', '')) IN ('EARTHQUAKE', 'SEISMIC', 'TREMOR');

DELETE FROM safety_content
WHERE scenario::text = 'EARTHQUAKE'
   OR title ILIKE '%earthquake%';

DELETE FROM public_updates
WHERE scenario::text = 'EARTHQUAKE';

DELETE FROM ai_recommendations
WHERE suggested_scenario::text = 'EARTHQUAKE';

DELETE FROM donation_campaigns dc
WHERE dc.scenario::text = 'EARTHQUAKE'
  AND NOT EXISTS (
      SELECT 1 FROM donations d WHERE d.campaign_id = dc.campaign_id
  );

DELETE FROM incidents i
WHERE i.scenario::text = 'EARTHQUAKE'
  AND NOT EXISTS (
      SELECT 1 FROM dispatch_orders o WHERE o.incident_id = i.incident_id
  )
  AND NOT EXISTS (
      SELECT 1 FROM incidents c WHERE c.canonical_incident_id = i.incident_id
  );

DELETE FROM resources r
WHERE (r.name ILIKE '%earthquake%' OR r.name ILIKE '%seismic%')
  AND NOT EXISTS (
      SELECT 1 FROM resource_assignments ra WHERE ra.resource_id = r.resource_id
  )
  AND NOT EXISTS (
      SELECT 1 FROM field_team_members ftm WHERE ftm.resource_id = r.resource_id
  );

UPDATE resources
SET capability_tags = capability_tags - 'earthquake_collapse'
WHERE capability_tags ? 'earthquake_collapse';
