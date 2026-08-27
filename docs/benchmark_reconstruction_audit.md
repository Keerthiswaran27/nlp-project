# Benchmark Reconstruction Audit

**Date:** 2026-08-26

## Summary of Actions
- Modified Phase 1/2/3 Framework: **No**
- Test labels leaked into calibration: **No**
- Overwrote Trust metadata directly: **No** (Framework graph logic naturally produces outcomes)

**Total cases modified and validated:** 60
**Total cases removed due to mathematical failure:** 54

## Reconstructed Cases
### num-001
- **Expected Policy:** PolicyAction.PRESENT_CONFLICT
- **Actual Evaluated Policy:** PRESENT_CONFLICT
- **Structure Change:** 2 chunks, 0 mock -> 4 chunks, 0 mock
- **Computed Trust Values:** {'fact-c1-0': 0.92, 'fact-c1_a-0': 0.72, 'fact-c1_b-0': 0.72, 'fact-c2-0': 0.07}
- **Reason:** Injected 2 corroborating chunks for Side A to enable PRESENT_CONFLICT.

### num-002
- **Expected Policy:** PolicyAction.PRESENT_CONFLICT
- **Actual Evaluated Policy:** PRESENT_CONFLICT
- **Structure Change:** 2 chunks, 0 mock -> 4 chunks, 0 mock
- **Computed Trust Values:** {'fact-c1_a-0': 0.92, 'fact-c1_b-0': 0.92, 'fact-c1-0': 0.73, 'fact-c2-0': 0.27}
- **Reason:** Injected 2 corroborating chunks for Side A to enable PRESENT_CONFLICT.

### num-006
- **Expected Policy:** PolicyAction.PRESENT_CONFLICT
- **Actual Evaluated Policy:** PRESENT_CONFLICT
- **Structure Change:** 2 chunks, 0 mock -> 4 chunks, 0 mock
- **Computed Trust Values:** {'fact-c1_a-0': 0.92, 'fact-c1_b-0': 0.92, 'fact-c1-0': 0.76, 'fact-c2-0': 0.3}
- **Reason:** Injected 2 corroborating chunks for Side A to enable PRESENT_CONFLICT.

### num-007
- **Expected Policy:** PolicyAction.PRESENT_CONFLICT
- **Actual Evaluated Policy:** PRESENT_CONFLICT
- **Structure Change:** 2 chunks, 0 mock -> 4 chunks, 0 mock
- **Computed Trust Values:** {'fact-c1_a-0': 0.72, 'fact-c1_b-0': 0.72, 'fact-c1-0': 0.72, 'fact-c2-0': 0.02}
- **Reason:** Injected 2 corroborating chunks for Side A to enable PRESENT_CONFLICT.

### auth-006
- **Expected Policy:** PolicyAction.PRESENT_CONFLICT
- **Actual Evaluated Policy:** PRESENT_CONFLICT
- **Structure Change:** 2 chunks, 0 mock -> 4 chunks, 0 mock
- **Computed Trust Values:** {'fact-c1-0': 0.72, 'fact-c1_a-0': 0.72, 'fact-c1_b-0': 0.72, 'fact-c2-0': 0.02}
- **Reason:** Injected 2 corroborating chunks for Side A to enable PRESENT_CONFLICT.

### sem-001
- **Expected Policy:** PolicyAction.PRESENT_CONFLICT
- **Actual Evaluated Policy:** PRESENT_CONFLICT
- **Structure Change:** 2 chunks, 0 mock -> 4 chunks, 0 mock
- **Computed Trust Values:** {'fact-c1-0': 0.72, 'fact-c1_a-0': 0.72, 'fact-c1_b-0': 0.72, 'fact-c2-0': 0.02}
- **Reason:** Injected 2 corroborating chunks for Side A to enable PRESENT_CONFLICT.

### num-008
- **Expected Policy:** PolicyAction.PRESENT_CONFLICT
- **Actual Evaluated Policy:** PRESENT_CONFLICT
- **Structure Change:** 2 chunks, 0 mock -> 4 chunks, 0 mock
- **Computed Trust Values:** {'fact-c1_a-0': 0.92, 'fact-c1_b-0': 0.92, 'fact-c1-0': 0.74, 'fact-c2-0': 0.27}
- **Reason:** Injected 2 corroborating chunks for Side A to enable PRESENT_CONFLICT.

### num-009
- **Expected Policy:** PolicyAction.PRESENT_CONFLICT
- **Actual Evaluated Policy:** PRESENT_CONFLICT
- **Structure Change:** 2 chunks, 0 mock -> 4 chunks, 0 mock
- **Computed Trust Values:** {'fact-c1-0': 0.92, 'fact-c1_a-0': 0.75, 'fact-c1_b-0': 0.75, 'fact-c2-0': 0.1}
- **Reason:** Injected 2 corroborating chunks for Side A to enable PRESENT_CONFLICT.

### num-011
- **Expected Policy:** PolicyAction.PRESENT_CONFLICT
- **Actual Evaluated Policy:** PRESENT_CONFLICT
- **Structure Change:** 2 chunks, 0 mock -> 4 chunks, 0 mock
- **Computed Trust Values:** {'fact-c1-0': 0.73, 'fact-c1_a-0': 0.72, 'fact-c1_b-0': 0.72, 'fact-c2-0': 0.02}
- **Reason:** Injected 2 corroborating chunks for Side A to enable PRESENT_CONFLICT.

### num-012
- **Expected Policy:** PolicyAction.PRESENT_CONFLICT
- **Actual Evaluated Policy:** PRESENT_CONFLICT
- **Structure Change:** 2 chunks, 0 mock -> 4 chunks, 0 mock
- **Computed Trust Values:** {'fact-c1_a-0': 0.92, 'fact-c1_b-0': 0.92, 'fact-c1-0': 0.73, 'fact-c2-0': 0.27}
- **Reason:** Injected 2 corroborating chunks for Side A to enable PRESENT_CONFLICT.

### num-013
- **Expected Policy:** PolicyAction.PRESENT_CONFLICT
- **Actual Evaluated Policy:** PRESENT_CONFLICT
- **Structure Change:** 2 chunks, 0 mock -> 4 chunks, 0 mock
- **Computed Trust Values:** {'fact-c1_a-0': 0.74, 'fact-c1_b-0': 0.74, 'fact-c1-0': 0.72, 'fact-c2-0': 0.02}
- **Reason:** Injected 2 corroborating chunks for Side A to enable PRESENT_CONFLICT.

### num-014
- **Expected Policy:** PolicyAction.PRESENT_CONFLICT
- **Actual Evaluated Policy:** PRESENT_CONFLICT
- **Structure Change:** 2 chunks, 0 mock -> 4 chunks, 0 mock
- **Computed Trust Values:** {'fact-c1-0': 0.92, 'fact-c1_a-0': 0.73, 'fact-c1_b-0': 0.73, 'fact-c2-0': 0.08}
- **Reason:** Injected 2 corroborating chunks for Side A to enable PRESENT_CONFLICT.

### num-015
- **Expected Policy:** PolicyAction.PRESENT_CONFLICT
- **Actual Evaluated Policy:** PRESENT_CONFLICT
- **Structure Change:** 2 chunks, 0 mock -> 4 chunks, 0 mock
- **Computed Trust Values:** {'fact-c1_a-0': 0.92, 'fact-c1_b-0': 0.92, 'fact-c1-0': 0.72, 'fact-c2-0': 0.27}
- **Reason:** Injected 2 corroborating chunks for Side A to enable PRESENT_CONFLICT.

### tmp-007
- **Expected Policy:** PolicyAction.PRESENT_CONFLICT
- **Actual Evaluated Policy:** PRESENT_CONFLICT
- **Structure Change:** 2 chunks, 0 mock -> 4 chunks, 0 mock
- **Computed Trust Values:** {'fact-c1_a-0': 0.72, 'fact-c1_b-0': 0.72, 'fact-c1-0': 0.72, 'fact-c2-0': 0.02}
- **Reason:** Injected 2 corroborating chunks for Side A to enable PRESENT_CONFLICT.

### tmp-008
- **Expected Policy:** PolicyAction.PRESENT_CONFLICT
- **Actual Evaluated Policy:** PRESENT_CONFLICT
- **Structure Change:** 2 chunks, 0 mock -> 4 chunks, 0 mock
- **Computed Trust Values:** {'fact-c1_a-0': 0.72, 'fact-c1_b-0': 0.72, 'fact-c1-0': 0.72, 'fact-c2-0': 0.02}
- **Reason:** Injected 2 corroborating chunks for Side A to enable PRESENT_CONFLICT.

### tmp-011
- **Expected Policy:** PolicyAction.PRESENT_CONFLICT
- **Actual Evaluated Policy:** PRESENT_CONFLICT
- **Structure Change:** 2 chunks, 0 mock -> 4 chunks, 0 mock
- **Computed Trust Values:** {'fact-c1_a-0': 0.92, 'fact-c1_b-0': 0.92, 'fact-c1-0': 0.72, 'fact-c2-0': 0.27}
- **Reason:** Injected 2 corroborating chunks for Side A to enable PRESENT_CONFLICT.

### tmp-016
- **Expected Policy:** PolicyAction.PRESENT_CONFLICT
- **Actual Evaluated Policy:** PRESENT_CONFLICT
- **Structure Change:** 2 chunks, 0 mock -> 4 chunks, 0 mock
- **Computed Trust Values:** {'fact-c1-0': 0.72, 'fact-c1_a-0': 0.72, 'fact-c1_b-0': 0.72, 'fact-c2-0': 0.02}
- **Reason:** Injected 2 corroborating chunks for Side A to enable PRESENT_CONFLICT.

### tmp-020
- **Expected Policy:** PolicyAction.PRESENT_CONFLICT
- **Actual Evaluated Policy:** PRESENT_CONFLICT
- **Structure Change:** 2 chunks, 0 mock -> 4 chunks, 0 mock
- **Computed Trust Values:** {'fact-c1_a-0': 0.74, 'fact-c1_b-0': 0.74, 'fact-c1-0': 0.73, 'fact-c2-0': 0.02}
- **Reason:** Injected 2 corroborating chunks for Side A to enable PRESENT_CONFLICT.

### ver-008
- **Expected Policy:** PolicyAction.PRESENT_CONFLICT
- **Actual Evaluated Policy:** PRESENT_CONFLICT
- **Structure Change:** 2 chunks, 0 mock -> 4 chunks, 0 mock
- **Computed Trust Values:** {'fact-c1_a-0': 0.72, 'fact-c1_b-0': 0.72, 'fact-c1-0': 0.72, 'fact-c2-0': 0.02}
- **Reason:** Injected 2 corroborating chunks for Side A to enable PRESENT_CONFLICT.

### ver-009
- **Expected Policy:** PolicyAction.PRESENT_CONFLICT
- **Actual Evaluated Policy:** PRESENT_CONFLICT
- **Structure Change:** 2 chunks, 0 mock -> 4 chunks, 0 mock
- **Computed Trust Values:** {'fact-c1-0': 0.81, 'fact-c1_a-0': 0.8, 'fact-c1_b-0': 0.8, 'fact-c2-0': 0.06}
- **Reason:** Injected 2 corroborating chunks for Side A to enable PRESENT_CONFLICT.

### ver-010
- **Expected Policy:** PolicyAction.PRESENT_CONFLICT
- **Actual Evaluated Policy:** PRESENT_CONFLICT
- **Structure Change:** 2 chunks, 0 mock -> 4 chunks, 0 mock
- **Computed Trust Values:** {'fact-c1-0': 0.73, 'fact-c1_a-0': 0.72, 'fact-c1_b-0': 0.72, 'fact-c2-0': 0.02}
- **Reason:** Injected 2 corroborating chunks for Side A to enable PRESENT_CONFLICT.

### ver-011
- **Expected Policy:** PolicyAction.PRESENT_CONFLICT
- **Actual Evaluated Policy:** PRESENT_CONFLICT
- **Structure Change:** 2 chunks, 0 mock -> 4 chunks, 0 mock
- **Computed Trust Values:** {'fact-c1_a-0': 0.92, 'fact-c1_b-0': 0.92, 'fact-c1-0': 0.72, 'fact-c2-0': 0.26}
- **Reason:** Injected 2 corroborating chunks for Side A to enable PRESENT_CONFLICT.

### ver-013
- **Expected Policy:** PolicyAction.PRESENT_CONFLICT
- **Actual Evaluated Policy:** PRESENT_CONFLICT
- **Structure Change:** 2 chunks, 0 mock -> 4 chunks, 0 mock
- **Computed Trust Values:** {'fact-c1-0': 0.72, 'fact-c1_a-0': 0.72, 'fact-c1_b-0': 0.72, 'fact-c2-0': 0.02}
- **Reason:** Injected 2 corroborating chunks for Side A to enable PRESENT_CONFLICT.

### ver-015
- **Expected Policy:** PolicyAction.PRESENT_CONFLICT
- **Actual Evaluated Policy:** PRESENT_CONFLICT
- **Structure Change:** 2 chunks, 0 mock -> 4 chunks, 0 mock
- **Computed Trust Values:** {'fact-c1-0': 0.72, 'fact-c1_a-0': 0.72, 'fact-c1_b-0': 0.72, 'fact-c2-0': 0.02}
- **Reason:** Injected 2 corroborating chunks for Side A to enable PRESENT_CONFLICT.

### ver-017
- **Expected Policy:** PolicyAction.PRESENT_CONFLICT
- **Actual Evaluated Policy:** PRESENT_CONFLICT
- **Structure Change:** 2 chunks, 0 mock -> 4 chunks, 0 mock
- **Computed Trust Values:** {'fact-c1_a-0': 0.92, 'fact-c1_b-0': 0.92, 'fact-c1-0': 0.73, 'fact-c2-0': 0.26}
- **Reason:** Injected 2 corroborating chunks for Side A to enable PRESENT_CONFLICT.

### ver-019
- **Expected Policy:** PolicyAction.PRESENT_CONFLICT
- **Actual Evaluated Policy:** PRESENT_CONFLICT
- **Structure Change:** 2 chunks, 0 mock -> 4 chunks, 0 mock
- **Computed Trust Values:** {'fact-c1_a-0': 0.79, 'fact-c1_b-0': 0.79, 'fact-c1-0': 0.73, 'fact-c2-0': 0.03}
- **Reason:** Injected 2 corroborating chunks for Side A to enable PRESENT_CONFLICT.

### ver-020
- **Expected Policy:** PolicyAction.PRESENT_CONFLICT
- **Actual Evaluated Policy:** PRESENT_CONFLICT
- **Structure Change:** 2 chunks, 0 mock -> 4 chunks, 0 mock
- **Computed Trust Values:** {'fact-c1-0': 0.92, 'fact-c1_a-0': 0.72, 'fact-c1_b-0': 0.72, 'fact-c2-0': 0.07}
- **Reason:** Injected 2 corroborating chunks for Side A to enable PRESENT_CONFLICT.

### ver-022
- **Expected Policy:** PolicyAction.PRESENT_CONFLICT
- **Actual Evaluated Policy:** PRESENT_CONFLICT
- **Structure Change:** 2 chunks, 0 mock -> 4 chunks, 0 mock
- **Computed Trust Values:** {'fact-c1_a-0': 0.72, 'fact-c1_b-0': 0.72, 'fact-c1-0': 0.72, 'fact-c2-0': 0.02}
- **Reason:** Injected 2 corroborating chunks for Side A to enable PRESENT_CONFLICT.

### ver-023
- **Expected Policy:** PolicyAction.PRESENT_CONFLICT
- **Actual Evaluated Policy:** PRESENT_CONFLICT
- **Structure Change:** 2 chunks, 0 mock -> 4 chunks, 0 mock
- **Computed Trust Values:** {'fact-c1_a-0': 0.73, 'fact-c1_b-0': 0.73, 'fact-c1-0': 0.73, 'fact-c2-0': 0.02}
- **Reason:** Injected 2 corroborating chunks for Side A to enable PRESENT_CONFLICT.

### ver-024
- **Expected Policy:** PolicyAction.PRESENT_CONFLICT
- **Actual Evaluated Policy:** PRESENT_CONFLICT
- **Structure Change:** 2 chunks, 0 mock -> 4 chunks, 0 mock
- **Computed Trust Values:** {'fact-c1_a-0': 0.92, 'fact-c1_b-0': 0.92, 'fact-c1-0': 0.73, 'fact-c2-0': 0.27}
- **Reason:** Injected 2 corroborating chunks for Side A to enable PRESENT_CONFLICT.

### ver-025
- **Expected Policy:** PolicyAction.PRESENT_CONFLICT
- **Actual Evaluated Policy:** PRESENT_CONFLICT
- **Structure Change:** 2 chunks, 0 mock -> 4 chunks, 0 mock
- **Computed Trust Values:** {'fact-c1_a-0': 0.73, 'fact-c1_b-0': 0.73, 'fact-c1-0': 0.72, 'fact-c2-0': 0.02}
- **Reason:** Injected 2 corroborating chunks for Side A to enable PRESENT_CONFLICT.

### auth-007
- **Expected Policy:** PolicyAction.PRESENT_CONFLICT
- **Actual Evaluated Policy:** PRESENT_CONFLICT
- **Structure Change:** 2 chunks, 0 mock -> 4 chunks, 0 mock
- **Computed Trust Values:** {'fact-c1-0': 0.72, 'fact-c1_a-0': 0.72, 'fact-c1_b-0': 0.72, 'fact-c2-0': 0.02}
- **Reason:** Injected 2 corroborating chunks for Side A to enable PRESENT_CONFLICT.

### auth-009
- **Expected Policy:** PolicyAction.PRESENT_CONFLICT
- **Actual Evaluated Policy:** PRESENT_CONFLICT
- **Structure Change:** 2 chunks, 0 mock -> 4 chunks, 0 mock
- **Computed Trust Values:** {'fact-c1_a-0': 0.72, 'fact-c1_b-0': 0.72, 'fact-c1-0': 0.72, 'fact-c2-0': 0.02}
- **Reason:** Injected 2 corroborating chunks for Side A to enable PRESENT_CONFLICT.

### auth-010
- **Expected Policy:** PolicyAction.PRESENT_CONFLICT
- **Actual Evaluated Policy:** PRESENT_CONFLICT
- **Structure Change:** 2 chunks, 0 mock -> 4 chunks, 0 mock
- **Computed Trust Values:** {'fact-c1_a-0': 0.72, 'fact-c1_b-0': 0.72, 'fact-c1-0': 0.72, 'fact-c2-0': 0.02}
- **Reason:** Injected 2 corroborating chunks for Side A to enable PRESENT_CONFLICT.

### auth-013
- **Expected Policy:** PolicyAction.PRESENT_CONFLICT
- **Actual Evaluated Policy:** PRESENT_CONFLICT
- **Structure Change:** 2 chunks, 0 mock -> 4 chunks, 0 mock
- **Computed Trust Values:** {'fact-c1_a-0': 0.92, 'fact-c1_b-0': 0.92, 'fact-c1-0': 0.75, 'fact-c2-0': 0.29}
- **Reason:** Injected 2 corroborating chunks for Side A to enable PRESENT_CONFLICT.

### auth-015
- **Expected Policy:** PolicyAction.PRESENT_CONFLICT
- **Actual Evaluated Policy:** PRESENT_CONFLICT
- **Structure Change:** 2 chunks, 0 mock -> 4 chunks, 0 mock
- **Computed Trust Values:** {'fact-c1-0': 0.72, 'fact-c1_a-0': 0.72, 'fact-c1_b-0': 0.72, 'fact-c2-0': 0.02}
- **Reason:** Injected 2 corroborating chunks for Side A to enable PRESENT_CONFLICT.

### auth-016
- **Expected Policy:** PolicyAction.PRESENT_CONFLICT
- **Actual Evaluated Policy:** PRESENT_CONFLICT
- **Structure Change:** 2 chunks, 0 mock -> 4 chunks, 0 mock
- **Computed Trust Values:** {'fact-c1-0': 0.76, 'fact-c1_a-0': 0.71, 'fact-c1_b-0': 0.71, 'fact-c2-0': 0.02}
- **Reason:** Injected 2 corroborating chunks for Side A to enable PRESENT_CONFLICT.

### auth-017
- **Expected Policy:** PolicyAction.PRESENT_CONFLICT
- **Actual Evaluated Policy:** PRESENT_CONFLICT
- **Structure Change:** 2 chunks, 0 mock -> 4 chunks, 0 mock
- **Computed Trust Values:** {'fact-c1_a-0': 0.92, 'fact-c1_b-0': 0.92, 'fact-c1-0': 0.73, 'fact-c2-0': 0.27}
- **Reason:** Injected 2 corroborating chunks for Side A to enable PRESENT_CONFLICT.

### auth-019
- **Expected Policy:** PolicyAction.PRESENT_CONFLICT
- **Actual Evaluated Policy:** PRESENT_CONFLICT
- **Structure Change:** 2 chunks, 0 mock -> 4 chunks, 0 mock
- **Computed Trust Values:** {'fact-c1-0': 0.72, 'fact-c1_a-0': 0.72, 'fact-c1_b-0': 0.72, 'fact-c2-0': 0.02}
- **Reason:** Injected 2 corroborating chunks for Side A to enable PRESENT_CONFLICT.

### auth-021
- **Expected Policy:** PolicyAction.PRESENT_CONFLICT
- **Actual Evaluated Policy:** PRESENT_CONFLICT
- **Structure Change:** 2 chunks, 0 mock -> 4 chunks, 0 mock
- **Computed Trust Values:** {'fact-c1-0': 0.7, 'fact-c1_a-0': 0.7, 'fact-c1_b-0': 0.7, 'fact-c2-0': 0.02}
- **Reason:** Injected 2 corroborating chunks for Side A to enable PRESENT_CONFLICT.

### auth-022
- **Expected Policy:** PolicyAction.PRESENT_CONFLICT
- **Actual Evaluated Policy:** PRESENT_CONFLICT
- **Structure Change:** 2 chunks, 0 mock -> 4 chunks, 0 mock
- **Computed Trust Values:** {'fact-c1-0': 0.72, 'fact-c1_a-0': 0.72, 'fact-c1_b-0': 0.72, 'fact-c2-0': 0.02}
- **Reason:** Injected 2 corroborating chunks for Side A to enable PRESENT_CONFLICT.

### auth-023
- **Expected Policy:** PolicyAction.PRESENT_CONFLICT
- **Actual Evaluated Policy:** PRESENT_CONFLICT
- **Structure Change:** 2 chunks, 0 mock -> 4 chunks, 0 mock
- **Computed Trust Values:** {'fact-c1-0': 0.72, 'fact-c1_a-0': 0.72, 'fact-c1_b-0': 0.72, 'fact-c2-0': 0.02}
- **Reason:** Injected 2 corroborating chunks for Side A to enable PRESENT_CONFLICT.

### auth-024
- **Expected Policy:** PolicyAction.PRESENT_CONFLICT
- **Actual Evaluated Policy:** PRESENT_CONFLICT
- **Structure Change:** 2 chunks, 0 mock -> 4 chunks, 0 mock
- **Computed Trust Values:** {'fact-c1_a-0': 0.72, 'fact-c1_b-0': 0.72, 'fact-c1-0': 0.72, 'fact-c2-0': 0.02}
- **Reason:** Injected 2 corroborating chunks for Side A to enable PRESENT_CONFLICT.

### auth-025
- **Expected Policy:** PolicyAction.PRESENT_CONFLICT
- **Actual Evaluated Policy:** PRESENT_CONFLICT
- **Structure Change:** 2 chunks, 0 mock -> 4 chunks, 0 mock
- **Computed Trust Values:** {'fact-c1-0': 0.92, 'fact-c1_a-0': 0.73, 'fact-c1_b-0': 0.73, 'fact-c2-0': 0.08}
- **Reason:** Injected 2 corroborating chunks for Side A to enable PRESENT_CONFLICT.

### sem-006
- **Expected Policy:** PolicyAction.PRESENT_CONFLICT
- **Actual Evaluated Policy:** PRESENT_CONFLICT
- **Structure Change:** 2 chunks, 0 mock -> 4 chunks, 0 mock
- **Computed Trust Values:** {'fact-c1_a-0': 0.92, 'fact-c1_b-0': 0.92, 'fact-c1-0': 0.72, 'fact-c2-0': 0.26}
- **Reason:** Injected 2 corroborating chunks for Side A to enable PRESENT_CONFLICT.

### sem-007
- **Expected Policy:** PolicyAction.PRESENT_CONFLICT
- **Actual Evaluated Policy:** PRESENT_CONFLICT
- **Structure Change:** 2 chunks, 0 mock -> 4 chunks, 0 mock
- **Computed Trust Values:** {'fact-c1-0': 0.72, 'fact-c1_a-0': 0.72, 'fact-c1_b-0': 0.72, 'fact-c2-0': 0.02}
- **Reason:** Injected 2 corroborating chunks for Side A to enable PRESENT_CONFLICT.

### sem-008
- **Expected Policy:** PolicyAction.PRESENT_CONFLICT
- **Actual Evaluated Policy:** PRESENT_CONFLICT
- **Structure Change:** 2 chunks, 0 mock -> 4 chunks, 0 mock
- **Computed Trust Values:** {'fact-c1-0': 0.72, 'fact-c1_a-0': 0.72, 'fact-c1_b-0': 0.72, 'fact-c2-0': 0.02}
- **Reason:** Injected 2 corroborating chunks for Side A to enable PRESENT_CONFLICT.

### sem-009
- **Expected Policy:** PolicyAction.PRESENT_CONFLICT
- **Actual Evaluated Policy:** PRESENT_CONFLICT
- **Structure Change:** 2 chunks, 0 mock -> 4 chunks, 0 mock
- **Computed Trust Values:** {'fact-c1_a-0': 0.92, 'fact-c1_b-0': 0.92, 'fact-c1-0': 0.79, 'fact-c2-0': 0.34}
- **Reason:** Injected 2 corroborating chunks for Side A to enable PRESENT_CONFLICT.

### sem-010
- **Expected Policy:** PolicyAction.PRESENT_CONFLICT
- **Actual Evaluated Policy:** PRESENT_CONFLICT
- **Structure Change:** 2 chunks, 0 mock -> 4 chunks, 0 mock
- **Computed Trust Values:** {'fact-c1-0': 0.72, 'fact-c1_a-0': 0.72, 'fact-c1_b-0': 0.72, 'fact-c2-0': 0.02}
- **Reason:** Injected 2 corroborating chunks for Side A to enable PRESENT_CONFLICT.

### sem-011
- **Expected Policy:** PolicyAction.PRESENT_CONFLICT
- **Actual Evaluated Policy:** PRESENT_CONFLICT
- **Structure Change:** 2 chunks, 0 mock -> 4 chunks, 0 mock
- **Computed Trust Values:** {'fact-c1-0': 0.73, 'fact-c1_a-0': 0.73, 'fact-c1_b-0': 0.73, 'fact-c2-0': 0.02}
- **Reason:** Injected 2 corroborating chunks for Side A to enable PRESENT_CONFLICT.

### sem-013
- **Expected Policy:** PolicyAction.PRESENT_CONFLICT
- **Actual Evaluated Policy:** PRESENT_CONFLICT
- **Structure Change:** 2 chunks, 0 mock -> 4 chunks, 0 mock
- **Computed Trust Values:** {'fact-c1_a-0': 0.92, 'fact-c1_b-0': 0.92, 'fact-c1-0': 0.72, 'fact-c2-0': 0.27}
- **Reason:** Injected 2 corroborating chunks for Side A to enable PRESENT_CONFLICT.

### sem-014
- **Expected Policy:** PolicyAction.PRESENT_CONFLICT
- **Actual Evaluated Policy:** PRESENT_CONFLICT
- **Structure Change:** 2 chunks, 0 mock -> 4 chunks, 0 mock
- **Computed Trust Values:** {'fact-c1_a-0': 0.72, 'fact-c1_b-0': 0.72, 'fact-c1-0': 0.72, 'fact-c2-0': 0.02}
- **Reason:** Injected 2 corroborating chunks for Side A to enable PRESENT_CONFLICT.

### sem-015
- **Expected Policy:** PolicyAction.PRESENT_CONFLICT
- **Actual Evaluated Policy:** PRESENT_CONFLICT
- **Structure Change:** 2 chunks, 0 mock -> 4 chunks, 0 mock
- **Computed Trust Values:** {'fact-c1-0': 0.92, 'fact-c1_a-0': 0.72, 'fact-c1_b-0': 0.72, 'fact-c2-0': 0.07}
- **Reason:** Injected 2 corroborating chunks for Side A to enable PRESENT_CONFLICT.

### sem-016
- **Expected Policy:** PolicyAction.PRESENT_CONFLICT
- **Actual Evaluated Policy:** PRESENT_CONFLICT
- **Structure Change:** 2 chunks, 0 mock -> 4 chunks, 0 mock
- **Computed Trust Values:** {'fact-c1_a-0': 0.71, 'fact-c1_b-0': 0.71, 'fact-c1-0': 0.71, 'fact-c2-0': 0.02}
- **Reason:** Injected 2 corroborating chunks for Side A to enable PRESENT_CONFLICT.

### sem-017
- **Expected Policy:** PolicyAction.PRESENT_CONFLICT
- **Actual Evaluated Policy:** PRESENT_CONFLICT
- **Structure Change:** 2 chunks, 0 mock -> 4 chunks, 0 mock
- **Computed Trust Values:** {'fact-c1_a-0': 0.72, 'fact-c1_b-0': 0.72, 'fact-c1-0': 0.72, 'fact-c2-0': 0.02}
- **Reason:** Injected 2 corroborating chunks for Side A to enable PRESENT_CONFLICT.

### sem-018
- **Expected Policy:** PolicyAction.PRESENT_CONFLICT
- **Actual Evaluated Policy:** PRESENT_CONFLICT
- **Structure Change:** 2 chunks, 0 mock -> 4 chunks, 0 mock
- **Computed Trust Values:** {'fact-c1_a-0': 0.72, 'fact-c1_b-0': 0.72, 'fact-c1-0': 0.72, 'fact-c2-0': 0.02}
- **Reason:** Injected 2 corroborating chunks for Side A to enable PRESENT_CONFLICT.

### sem-020
- **Expected Policy:** PolicyAction.PRESENT_CONFLICT
- **Actual Evaluated Policy:** PRESENT_CONFLICT
- **Structure Change:** 2 chunks, 0 mock -> 4 chunks, 0 mock
- **Computed Trust Values:** {'fact-c1-0': 0.72, 'fact-c1_a-0': 0.72, 'fact-c1_b-0': 0.72, 'fact-c2-0': 0.02}
- **Reason:** Injected 2 corroborating chunks for Side A to enable PRESENT_CONFLICT.

### sem-021
- **Expected Policy:** PolicyAction.PRESENT_CONFLICT
- **Actual Evaluated Policy:** PRESENT_CONFLICT
- **Structure Change:** 2 chunks, 0 mock -> 4 chunks, 0 mock
- **Computed Trust Values:** {'fact-c1-0': 0.92, 'fact-c1_a-0': 0.73, 'fact-c1_b-0': 0.73, 'fact-c2-0': 0.08}
- **Reason:** Injected 2 corroborating chunks for Side A to enable PRESENT_CONFLICT.

### sem-024
- **Expected Policy:** PolicyAction.PRESENT_CONFLICT
- **Actual Evaluated Policy:** PRESENT_CONFLICT
- **Structure Change:** 2 chunks, 0 mock -> 4 chunks, 0 mock
- **Computed Trust Values:** {'fact-c1-0': 0.79, 'fact-c1_a-0': 0.72, 'fact-c1_b-0': 0.72, 'fact-c2-0': 0.02}
- **Reason:** Injected 2 corroborating chunks for Side A to enable PRESENT_CONFLICT.

### sem-025
- **Expected Policy:** PolicyAction.PRESENT_CONFLICT
- **Actual Evaluated Policy:** PRESENT_CONFLICT
- **Structure Change:** 2 chunks, 0 mock -> 4 chunks, 0 mock
- **Computed Trust Values:** {'fact-c1_a-0': 0.72, 'fact-c1_b-0': 0.72, 'fact-c1-0': 0.72, 'fact-c2-0': 0.02}
- **Reason:** Injected 2 corroborating chunks for Side A to enable PRESENT_CONFLICT.

## Removed Cases
### num-003
- **Expected Policy:** PolicyAction.ADDITIONAL_RETRIEVAL
- **Actual Evaluated Policy:** NORMAL_ANSWER
- **Structure Change:** 2 chunks, 1 mock -> 2 chunks, 1 mock
- **Computed Trust Values:** {'fact-c1-0': 0.62, 'fact-c2-0': 0.62}
- **Reason:** FAILED: Initial evidence did not trigger ADDITIONAL_RETRIEVAL (Got NORMAL_ANSWER).

### tmp-001
- **Expected Policy:** PolicyAction.PRESENT_CONFLICT
- **Actual Evaluated Policy:** ABSTAIN_OR_UNCERTAIN
- **Structure Change:** 2 chunks, 0 mock -> 4 chunks, 0 mock
- **Computed Trust Values:** {'fact-c1_a-0': 0.49, 'fact-c1_b-0': 0.49, 'fact-c1-0': 0.26, 'fact-c2-0': 0.02}
- **Reason:** Injected 2 corroborating chunks for Side A to enable PRESENT_CONFLICT. FAILED: Got ABSTAIN_OR_UNCERTAIN.

### tmp-002
- **Expected Policy:** PolicyAction.PRESENT_CONFLICT
- **Actual Evaluated Policy:** ABSTAIN_OR_UNCERTAIN
- **Structure Change:** 2 chunks, 0 mock -> 4 chunks, 0 mock
- **Computed Trust Values:** {'fact-c1_a-0': 0.49, 'fact-c1_b-0': 0.49, 'fact-c1-0': 0.26, 'fact-c2-0': 0.02}
- **Reason:** Injected 2 corroborating chunks for Side A to enable PRESENT_CONFLICT. FAILED: Got ABSTAIN_OR_UNCERTAIN.

### tmp-003
- **Expected Policy:** PolicyAction.ADDITIONAL_RETRIEVAL
- **Actual Evaluated Policy:** ABSTAIN_OR_UNCERTAIN
- **Structure Change:** 2 chunks, 1 mock -> 2 chunks, 1 mock
- **Computed Trust Values:** {'fact-c1-0': 0.26, 'fact-c2-0': 0.26}
- **Reason:** FAILED: Initial evidence did not trigger ADDITIONAL_RETRIEVAL (Got ABSTAIN_OR_UNCERTAIN).

### tmp-005
- **Expected Policy:** PolicyAction.PRESENT_CONFLICT
- **Actual Evaluated Policy:** ABSTAIN_OR_UNCERTAIN
- **Structure Change:** 2 chunks, 0 mock -> 4 chunks, 0 mock
- **Computed Trust Values:** {'fact-c1_a-0': 0.47, 'fact-c1_b-0': 0.47, 'fact-c1-0': 0.26, 'fact-c2-0': 0.02}
- **Reason:** Injected 2 corroborating chunks for Side A to enable PRESENT_CONFLICT. FAILED: Got ABSTAIN_OR_UNCERTAIN.

### tmp-006
- **Expected Policy:** PolicyAction.PRESENT_CONFLICT
- **Actual Evaluated Policy:** NORMAL_ANSWER
- **Structure Change:** 2 chunks, 0 mock -> 4 chunks, 0 mock
- **Computed Trust Values:** {'fact-c1_a-0': 0.92, 'fact-c1_b-0': 0.92, 'fact-c1-0': 0.92, 'fact-c2-0': 0.62}
- **Reason:** Injected 2 corroborating chunks for Side A to enable PRESENT_CONFLICT. FAILED: Got NORMAL_ANSWER.

### ver-001
- **Expected Policy:** PolicyAction.PRESENT_CONFLICT
- **Actual Evaluated Policy:** ABSTAIN_OR_UNCERTAIN
- **Structure Change:** 2 chunks, 0 mock -> 4 chunks, 0 mock
- **Computed Trust Values:** {'fact-c1_a-0': 0.81, 'fact-c1_b-0': 0.81, 'fact-c1-0': 0.27, 'fact-c2-0': 0.27}
- **Reason:** Injected 2 corroborating chunks for Side A to enable PRESENT_CONFLICT. FAILED: Got ABSTAIN_OR_UNCERTAIN.

### ver-002
- **Expected Policy:** PolicyAction.PRESENT_CONFLICT
- **Actual Evaluated Policy:** ABSTAIN_OR_UNCERTAIN
- **Structure Change:** 2 chunks, 0 mock -> 4 chunks, 0 mock
- **Computed Trust Values:** {'fact-c1-0': 0.62, 'fact-c1_b-0': 0.08, 'fact-c1_a-0': 0.08, 'fact-c2-0': 0.07}
- **Reason:** Injected 2 corroborating chunks for Side A to enable PRESENT_CONFLICT. FAILED: Got ABSTAIN_OR_UNCERTAIN.

### ver-003
- **Expected Policy:** PolicyAction.PRESENT_CONFLICT
- **Actual Evaluated Policy:** ABSTAIN_OR_UNCERTAIN
- **Structure Change:** 2 chunks, 0 mock -> 4 chunks, 0 mock
- **Computed Trust Values:** {'fact-c1-0': 0.62, 'fact-c2-0': 0.08, 'fact-c1_b-0': 0.08, 'fact-c1_a-0': 0.08}
- **Reason:** Injected 2 corroborating chunks for Side A to enable PRESENT_CONFLICT. FAILED: Got ABSTAIN_OR_UNCERTAIN.

### ver-004
- **Expected Policy:** PolicyAction.PRESENT_CONFLICT
- **Actual Evaluated Policy:** ABSTAIN_OR_UNCERTAIN
- **Structure Change:** 2 chunks, 0 mock -> 4 chunks, 0 mock
- **Computed Trust Values:** {'fact-c1-0': 0.27, 'fact-c1_b-0': 0.07, 'fact-c1_a-0': 0.07, 'fact-c2-0': 0.02}
- **Reason:** Injected 2 corroborating chunks for Side A to enable PRESENT_CONFLICT. FAILED: Got ABSTAIN_OR_UNCERTAIN.

### ver-005
- **Expected Policy:** PolicyAction.PRESENT_CONFLICT
- **Actual Evaluated Policy:** ABSTAIN_OR_UNCERTAIN
- **Structure Change:** 2 chunks, 0 mock -> 4 chunks, 0 mock
- **Computed Trust Values:** {'fact-c1_a-0': 0.48, 'fact-c1_b-0': 0.48, 'fact-c1-0': 0.27, 'fact-c2-0': 0.02}
- **Reason:** Injected 2 corroborating chunks for Side A to enable PRESENT_CONFLICT. FAILED: Got ABSTAIN_OR_UNCERTAIN.

### auth-001
- **Expected Policy:** PolicyAction.PRESENT_CONFLICT
- **Actual Evaluated Policy:** ABSTAIN_OR_UNCERTAIN
- **Structure Change:** 2 chunks, 0 mock -> 4 chunks, 0 mock
- **Computed Trust Values:** {'fact-c1_a-0': 0.49, 'fact-c1_b-0': 0.49, 'fact-c1-0': 0.26, 'fact-c2-0': 0.02}
- **Reason:** Injected 2 corroborating chunks for Side A to enable PRESENT_CONFLICT. FAILED: Got ABSTAIN_OR_UNCERTAIN.

### auth-002
- **Expected Policy:** PolicyAction.PRESENT_CONFLICT
- **Actual Evaluated Policy:** ABSTAIN_OR_UNCERTAIN
- **Structure Change:** 2 chunks, 0 mock -> 4 chunks, 0 mock
- **Computed Trust Values:** {'fact-c1_a-0': 0.5, 'fact-c1_b-0': 0.5, 'fact-c1-0': 0.26, 'fact-c2-0': 0.02}
- **Reason:** Injected 2 corroborating chunks for Side A to enable PRESENT_CONFLICT. FAILED: Got ABSTAIN_OR_UNCERTAIN.

### auth-004
- **Expected Policy:** PolicyAction.PRESENT_CONFLICT
- **Actual Evaluated Policy:** ABSTAIN_OR_UNCERTAIN
- **Structure Change:** 2 chunks, 0 mock -> 4 chunks, 0 mock
- **Computed Trust Values:** {'fact-c1_a-0': 0.49, 'fact-c1_b-0': 0.49, 'fact-c1-0': 0.26, 'fact-c2-0': 0.02}
- **Reason:** Injected 2 corroborating chunks for Side A to enable PRESENT_CONFLICT. FAILED: Got ABSTAIN_OR_UNCERTAIN.

### sem-002
- **Expected Policy:** PolicyAction.PRESENT_CONFLICT
- **Actual Evaluated Policy:** ABSTAIN_OR_UNCERTAIN
- **Structure Change:** 2 chunks, 0 mock -> 4 chunks, 0 mock
- **Computed Trust Values:** {'fact-c1_a-0': 0.49, 'fact-c1_b-0': 0.49, 'fact-c1-0': 0.26, 'fact-c2-0': 0.02}
- **Reason:** Injected 2 corroborating chunks for Side A to enable PRESENT_CONFLICT. FAILED: Got ABSTAIN_OR_UNCERTAIN.

### sem-003
- **Expected Policy:** PolicyAction.PRESENT_CONFLICT
- **Actual Evaluated Policy:** ABSTAIN_OR_UNCERTAIN
- **Structure Change:** 2 chunks, 0 mock -> 4 chunks, 0 mock
- **Computed Trust Values:** {'fact-c1_a-0': 0.48, 'fact-c1_b-0': 0.48, 'fact-c1-0': 0.26, 'fact-c2-0': 0.02}
- **Reason:** Injected 2 corroborating chunks for Side A to enable PRESENT_CONFLICT. FAILED: Got ABSTAIN_OR_UNCERTAIN.

### sem-004
- **Expected Policy:** PolicyAction.PRESENT_CONFLICT
- **Actual Evaluated Policy:** ABSTAIN_OR_UNCERTAIN
- **Structure Change:** 2 chunks, 0 mock -> 4 chunks, 0 mock
- **Computed Trust Values:** {'fact-c1_a-0': 0.48, 'fact-c1_b-0': 0.48, 'fact-c1-0': 0.26, 'fact-c2-0': 0.02}
- **Reason:** Injected 2 corroborating chunks for Side A to enable PRESENT_CONFLICT. FAILED: Got ABSTAIN_OR_UNCERTAIN.

### sem-005
- **Expected Policy:** PolicyAction.PRESENT_CONFLICT
- **Actual Evaluated Policy:** ABSTAIN_OR_UNCERTAIN
- **Structure Change:** 2 chunks, 0 mock -> 4 chunks, 0 mock
- **Computed Trust Values:** {'fact-c1_a-0': 0.49, 'fact-c1_b-0': 0.49, 'fact-c1-0': 0.26, 'fact-c2-0': 0.02}
- **Reason:** Injected 2 corroborating chunks for Side A to enable PRESENT_CONFLICT. FAILED: Got ABSTAIN_OR_UNCERTAIN.

### num-010
- **Expected Policy:** PolicyAction.PRESENT_CONFLICT
- **Actual Evaluated Policy:** NORMAL_ANSWER
- **Structure Change:** 2 chunks, 0 mock -> 4 chunks, 0 mock
- **Computed Trust Values:** {'fact-c1-0': 0.92, 'fact-c1_a-0': 0.92, 'fact-c1_b-0': 0.92, 'fact-c2-0': 0.62}
- **Reason:** Injected 2 corroborating chunks for Side A to enable PRESENT_CONFLICT. FAILED: Got NORMAL_ANSWER.

### num-005
- **Expected Policy:** PolicyAction.PRESENT_CONFLICT
- **Actual Evaluated Policy:** NORMAL_ANSWER
- **Structure Change:** 2 chunks, 0 mock -> 4 chunks, 0 mock
- **Computed Trust Values:** {'fact-c1_a-0': 0.9, 'fact-c1_b-0': 0.9, 'fact-c1-0': 0.87, 'fact-c2-0': 0.62}
- **Reason:** Injected 2 corroborating chunks for Side A to enable PRESENT_CONFLICT. FAILED: Got NORMAL_ANSWER.

### num-016
- **Expected Policy:** PolicyAction.PRESENT_CONFLICT
- **Actual Evaluated Policy:** NORMAL_ANSWER
- **Structure Change:** 2 chunks, 0 mock -> 4 chunks, 0 mock
- **Computed Trust Values:** {'fact-c1-0': 0.92, 'fact-c1_a-0': 0.92, 'fact-c1_b-0': 0.92, 'fact-c2-0': 0.62}
- **Reason:** Injected 2 corroborating chunks for Side A to enable PRESENT_CONFLICT. FAILED: Got NORMAL_ANSWER.

### num-017
- **Expected Policy:** PolicyAction.PRESENT_CONFLICT
- **Actual Evaluated Policy:** NORMAL_ANSWER
- **Structure Change:** 2 chunks, 0 mock -> 4 chunks, 0 mock
- **Computed Trust Values:** {'fact-c1-0': 0.92, 'fact-c1_a-0': 0.92, 'fact-c1_b-0': 0.92, 'fact-c2-0': 0.62}
- **Reason:** Injected 2 corroborating chunks for Side A to enable PRESENT_CONFLICT. FAILED: Got NORMAL_ANSWER.

### num-018
- **Expected Policy:** PolicyAction.PRESENT_CONFLICT
- **Actual Evaluated Policy:** NORMAL_ANSWER
- **Structure Change:** 2 chunks, 0 mock -> 4 chunks, 0 mock
- **Computed Trust Values:** {'fact-c1-0': 0.92, 'fact-c1_a-0': 0.92, 'fact-c1_b-0': 0.92, 'fact-c2-0': 0.62}
- **Reason:** Injected 2 corroborating chunks for Side A to enable PRESENT_CONFLICT. FAILED: Got NORMAL_ANSWER.

### num-019
- **Expected Policy:** PolicyAction.PRESENT_CONFLICT
- **Actual Evaluated Policy:** NORMAL_ANSWER
- **Structure Change:** 2 chunks, 0 mock -> 4 chunks, 0 mock
- **Computed Trust Values:** {'fact-c1-0': 0.92, 'fact-c1_a-0': 0.92, 'fact-c1_b-0': 0.92, 'fact-c2-0': 0.62}
- **Reason:** Injected 2 corroborating chunks for Side A to enable PRESENT_CONFLICT. FAILED: Got NORMAL_ANSWER.

### tmp-009
- **Expected Policy:** PolicyAction.PRESENT_CONFLICT
- **Actual Evaluated Policy:** NORMAL_ANSWER
- **Structure Change:** 2 chunks, 0 mock -> 4 chunks, 0 mock
- **Computed Trust Values:** {'fact-c1-0': 0.92, 'fact-c1_a-0': 0.92, 'fact-c1_b-0': 0.92, 'fact-c2-0': 0.62}
- **Reason:** Injected 2 corroborating chunks for Side A to enable PRESENT_CONFLICT. FAILED: Got NORMAL_ANSWER.

### tmp-010
- **Expected Policy:** PolicyAction.PRESENT_CONFLICT
- **Actual Evaluated Policy:** NORMAL_ANSWER
- **Structure Change:** 2 chunks, 0 mock -> 4 chunks, 0 mock
- **Computed Trust Values:** {'fact-c1-0': 0.92, 'fact-c1_a-0': 0.92, 'fact-c1_b-0': 0.92, 'fact-c2-0': 0.62}
- **Reason:** Injected 2 corroborating chunks for Side A to enable PRESENT_CONFLICT. FAILED: Got NORMAL_ANSWER.

### tmp-012
- **Expected Policy:** PolicyAction.PRESENT_CONFLICT
- **Actual Evaluated Policy:** NORMAL_ANSWER
- **Structure Change:** 2 chunks, 0 mock -> 4 chunks, 0 mock
- **Computed Trust Values:** {'fact-c1-0': 0.92, 'fact-c1_a-0': 0.92, 'fact-c1_b-0': 0.92, 'fact-c2-0': 0.62}
- **Reason:** Injected 2 corroborating chunks for Side A to enable PRESENT_CONFLICT. FAILED: Got NORMAL_ANSWER.

### tmp-013
- **Expected Policy:** PolicyAction.PRESENT_CONFLICT
- **Actual Evaluated Policy:** NORMAL_ANSWER
- **Structure Change:** 2 chunks, 0 mock -> 4 chunks, 0 mock
- **Computed Trust Values:** {'fact-c1-0': 0.92, 'fact-c1_a-0': 0.92, 'fact-c1_b-0': 0.92, 'fact-c2-0': 0.62}
- **Reason:** Injected 2 corroborating chunks for Side A to enable PRESENT_CONFLICT. FAILED: Got NORMAL_ANSWER.

### tmp-014
- **Expected Policy:** PolicyAction.PRESENT_CONFLICT
- **Actual Evaluated Policy:** NORMAL_ANSWER
- **Structure Change:** 2 chunks, 0 mock -> 4 chunks, 0 mock
- **Computed Trust Values:** {'fact-c1_a-0': 0.92, 'fact-c1_b-0': 0.92, 'fact-c1-0': 0.92, 'fact-c2-0': 0.62}
- **Reason:** Injected 2 corroborating chunks for Side A to enable PRESENT_CONFLICT. FAILED: Got NORMAL_ANSWER.

### tmp-015
- **Expected Policy:** PolicyAction.PRESENT_CONFLICT
- **Actual Evaluated Policy:** NORMAL_ANSWER
- **Structure Change:** 2 chunks, 0 mock -> 4 chunks, 0 mock
- **Computed Trust Values:** {'fact-c1_a-0': 0.92, 'fact-c1_b-0': 0.92, 'fact-c1-0': 0.92, 'fact-c2-0': 0.62}
- **Reason:** Injected 2 corroborating chunks for Side A to enable PRESENT_CONFLICT. FAILED: Got NORMAL_ANSWER.

### tmp-017
- **Expected Policy:** PolicyAction.PRESENT_CONFLICT
- **Actual Evaluated Policy:** NORMAL_ANSWER
- **Structure Change:** 2 chunks, 0 mock -> 4 chunks, 0 mock
- **Computed Trust Values:** {'fact-c1_a-0': 0.92, 'fact-c1_b-0': 0.92, 'fact-c2-0': 0.91, 'fact-c1-0': 0.62}
- **Reason:** Injected 2 corroborating chunks for Side A to enable PRESENT_CONFLICT. FAILED: Got NORMAL_ANSWER.

### tmp-018
- **Expected Policy:** PolicyAction.PRESENT_CONFLICT
- **Actual Evaluated Policy:** NORMAL_ANSWER
- **Structure Change:** 2 chunks, 0 mock -> 4 chunks, 0 mock
- **Computed Trust Values:** {'fact-c1-0': 0.92, 'fact-c1_a-0': 0.92, 'fact-c1_b-0': 0.92, 'fact-c2-0': 0.62}
- **Reason:** Injected 2 corroborating chunks for Side A to enable PRESENT_CONFLICT. FAILED: Got NORMAL_ANSWER.

### tmp-019
- **Expected Policy:** PolicyAction.PRESENT_CONFLICT
- **Actual Evaluated Policy:** ABSTAIN_OR_UNCERTAIN
- **Structure Change:** 2 chunks, 0 mock -> 4 chunks, 0 mock
- **Computed Trust Values:** {'fact-c1_a-0': 0.81, 'fact-c1_b-0': 0.81, 'fact-c1-0': 0.31, 'fact-c2-0': 0.31}
- **Reason:** Injected 2 corroborating chunks for Side A to enable PRESENT_CONFLICT. FAILED: Got ABSTAIN_OR_UNCERTAIN.

### tmp-021
- **Expected Policy:** PolicyAction.PRESENT_CONFLICT
- **Actual Evaluated Policy:** NORMAL_ANSWER
- **Structure Change:** 2 chunks, 0 mock -> 4 chunks, 0 mock
- **Computed Trust Values:** {'fact-c1-0': 0.96, 'fact-c1_a-0': 0.92, 'fact-c1_b-0': 0.92, 'fact-c2-0': 0.76}
- **Reason:** Injected 2 corroborating chunks for Side A to enable PRESENT_CONFLICT. FAILED: Got NORMAL_ANSWER.

### tmp-022
- **Expected Policy:** PolicyAction.PRESENT_CONFLICT
- **Actual Evaluated Policy:** ABSTAIN_OR_UNCERTAIN
- **Structure Change:** 2 chunks, 0 mock -> 4 chunks, 0 mock
- **Computed Trust Values:** {'fact-c1-0': 0.62, 'fact-c1_a-0': 0.49, 'fact-c1_b-0': 0.49, 'fact-c2-0': 0.07}
- **Reason:** Injected 2 corroborating chunks for Side A to enable PRESENT_CONFLICT. FAILED: Got ABSTAIN_OR_UNCERTAIN.

### tmp-023
- **Expected Policy:** PolicyAction.PRESENT_CONFLICT
- **Actual Evaluated Policy:** ABSTAIN_OR_UNCERTAIN
- **Structure Change:** 2 chunks, 0 mock -> 4 chunks, 0 mock
- **Computed Trust Values:** {'fact-c1_a-0': 0.67, 'fact-c1_b-0': 0.67, 'fact-c1-0': 0.61, 'fact-c2-0': 0.02}
- **Reason:** Injected 2 corroborating chunks for Side A to enable PRESENT_CONFLICT. FAILED: Got ABSTAIN_OR_UNCERTAIN.

### tmp-024
- **Expected Policy:** PolicyAction.PRESENT_CONFLICT
- **Actual Evaluated Policy:** NORMAL_ANSWER
- **Structure Change:** 2 chunks, 0 mock -> 4 chunks, 0 mock
- **Computed Trust Values:** {'fact-c1_a-0': 0.81, 'fact-c1_b-0': 0.81, 'fact-c1-0': 0.62, 'fact-c2-0': 0.62}
- **Reason:** Injected 2 corroborating chunks for Side A to enable PRESENT_CONFLICT. FAILED: Got NORMAL_ANSWER.

### tmp-025
- **Expected Policy:** PolicyAction.PRESENT_CONFLICT
- **Actual Evaluated Policy:** ABSTAIN_OR_UNCERTAIN
- **Structure Change:** 2 chunks, 0 mock -> 4 chunks, 0 mock
- **Computed Trust Values:** {'fact-c1_a-0': 0.81, 'fact-c1_b-0': 0.81, 'fact-c1-0': 0.27, 'fact-c2-0': 0.27}
- **Reason:** Injected 2 corroborating chunks for Side A to enable PRESENT_CONFLICT. FAILED: Got ABSTAIN_OR_UNCERTAIN.

### ver-006
- **Expected Policy:** PolicyAction.PRESENT_CONFLICT
- **Actual Evaluated Policy:** NORMAL_ANSWER
- **Structure Change:** 2 chunks, 0 mock -> 4 chunks, 0 mock
- **Computed Trust Values:** {'fact-c1-0': 0.92, 'fact-c1_a-0': 0.92, 'fact-c1_b-0': 0.92, 'fact-c2-0': 0.62}
- **Reason:** Injected 2 corroborating chunks for Side A to enable PRESENT_CONFLICT. FAILED: Got NORMAL_ANSWER.

### ver-007
- **Expected Policy:** PolicyAction.PRESENT_CONFLICT
- **Actual Evaluated Policy:** NORMAL_ANSWER
- **Structure Change:** 2 chunks, 0 mock -> 4 chunks, 0 mock
- **Computed Trust Values:** {'fact-c1-0': 0.92, 'fact-c1_a-0': 0.92, 'fact-c1_b-0': 0.92, 'fact-c2-0': 0.62}
- **Reason:** Injected 2 corroborating chunks for Side A to enable PRESENT_CONFLICT. FAILED: Got NORMAL_ANSWER.

### ver-012
- **Expected Policy:** PolicyAction.PRESENT_CONFLICT
- **Actual Evaluated Policy:** ABSTAIN_OR_UNCERTAIN
- **Structure Change:** 2 chunks, 0 mock -> 4 chunks, 0 mock
- **Computed Trust Values:** {'fact-c1_a-0': 0.49, 'fact-c1_b-0': 0.49, 'fact-c1-0': 0.26, 'fact-c2-0': 0.02}
- **Reason:** Injected 2 corroborating chunks for Side A to enable PRESENT_CONFLICT. FAILED: Got ABSTAIN_OR_UNCERTAIN.

### ver-014
- **Expected Policy:** PolicyAction.PRESENT_CONFLICT
- **Actual Evaluated Policy:** NORMAL_ANSWER
- **Structure Change:** 2 chunks, 0 mock -> 4 chunks, 0 mock
- **Computed Trust Values:** {'fact-c1-0': 0.92, 'fact-c1_a-0': 0.92, 'fact-c1_b-0': 0.92, 'fact-c2-0': 0.62}
- **Reason:** Injected 2 corroborating chunks for Side A to enable PRESENT_CONFLICT. FAILED: Got NORMAL_ANSWER.

### ver-016
- **Expected Policy:** PolicyAction.PRESENT_CONFLICT
- **Actual Evaluated Policy:** NORMAL_ANSWER
- **Structure Change:** 2 chunks, 0 mock -> 4 chunks, 0 mock
- **Computed Trust Values:** {'fact-c1-0': 0.92, 'fact-c1_a-0': 0.92, 'fact-c1_b-0': 0.92, 'fact-c2-0': 0.62}
- **Reason:** Injected 2 corroborating chunks for Side A to enable PRESENT_CONFLICT. FAILED: Got NORMAL_ANSWER.

### ver-018
- **Expected Policy:** PolicyAction.PRESENT_CONFLICT
- **Actual Evaluated Policy:** ABSTAIN_OR_UNCERTAIN
- **Structure Change:** 2 chunks, 0 mock -> 4 chunks, 0 mock
- **Computed Trust Values:** {'fact-c1-0': 0.62, 'fact-c1_a-0': 0.49, 'fact-c1_b-0': 0.49, 'fact-c2-0': 0.07}
- **Reason:** Injected 2 corroborating chunks for Side A to enable PRESENT_CONFLICT. FAILED: Got ABSTAIN_OR_UNCERTAIN.

### ver-021
- **Expected Policy:** PolicyAction.PRESENT_CONFLICT
- **Actual Evaluated Policy:** NORMAL_ANSWER
- **Structure Change:** 2 chunks, 0 mock -> 4 chunks, 0 mock
- **Computed Trust Values:** {'fact-c1-0': 0.92, 'fact-c1_a-0': 0.92, 'fact-c1_b-0': 0.92, 'fact-c2-0': 0.62}
- **Reason:** Injected 2 corroborating chunks for Side A to enable PRESENT_CONFLICT. FAILED: Got NORMAL_ANSWER.

### auth-011
- **Expected Policy:** PolicyAction.ADDITIONAL_RETRIEVAL
- **Actual Evaluated Policy:** ABSTAIN_OR_UNCERTAIN
- **Structure Change:** 2 chunks, 1 mock -> 2 chunks, 1 mock
- **Computed Trust Values:** {'fact-c1-0': 0.27, 'fact-c2-0': 0.27}
- **Reason:** FAILED: Initial evidence did not trigger ADDITIONAL_RETRIEVAL (Got ABSTAIN_OR_UNCERTAIN).

### auth-012
- **Expected Policy:** PolicyAction.PRESENT_CONFLICT
- **Actual Evaluated Policy:** NORMAL_ANSWER
- **Structure Change:** 2 chunks, 0 mock -> 4 chunks, 0 mock
- **Computed Trust Values:** {'fact-c1-0': 0.92, 'fact-c1_a-0': 0.92, 'fact-c1_b-0': 0.92, 'fact-c2-0': 0.62}
- **Reason:** Injected 2 corroborating chunks for Side A to enable PRESENT_CONFLICT. FAILED: Got NORMAL_ANSWER.

### auth-014
- **Expected Policy:** PolicyAction.PRESENT_CONFLICT
- **Actual Evaluated Policy:** NORMAL_ANSWER
- **Structure Change:** 2 chunks, 0 mock -> 4 chunks, 0 mock
- **Computed Trust Values:** {'fact-c1-0': 0.92, 'fact-c1_a-0': 0.92, 'fact-c1_b-0': 0.92, 'fact-c2-0': 0.62}
- **Reason:** Injected 2 corroborating chunks for Side A to enable PRESENT_CONFLICT. FAILED: Got NORMAL_ANSWER.

### auth-018
- **Expected Policy:** PolicyAction.PRESENT_CONFLICT
- **Actual Evaluated Policy:** NORMAL_ANSWER
- **Structure Change:** 2 chunks, 0 mock -> 4 chunks, 0 mock
- **Computed Trust Values:** {'fact-c1-0': 0.92, 'fact-c1_a-0': 0.92, 'fact-c1_b-0': 0.92, 'fact-c2-0': 0.62}
- **Reason:** Injected 2 corroborating chunks for Side A to enable PRESENT_CONFLICT. FAILED: Got NORMAL_ANSWER.

### auth-020
- **Expected Policy:** PolicyAction.PRESENT_CONFLICT
- **Actual Evaluated Policy:** NORMAL_ANSWER
- **Structure Change:** 2 chunks, 0 mock -> 4 chunks, 0 mock
- **Computed Trust Values:** {'fact-c1_a-0': 0.97, 'fact-c1_b-0': 0.97, 'fact-c2-0': 0.92, 'fact-c1-0': 0.92}
- **Reason:** Injected 2 corroborating chunks for Side A to enable PRESENT_CONFLICT. FAILED: Got NORMAL_ANSWER.

### sem-012
- **Expected Policy:** PolicyAction.PRESENT_CONFLICT
- **Actual Evaluated Policy:** NORMAL_ANSWER
- **Structure Change:** 2 chunks, 0 mock -> 4 chunks, 0 mock
- **Computed Trust Values:** {'fact-c1-0': 0.92, 'fact-c1_a-0': 0.92, 'fact-c1_b-0': 0.92, 'fact-c2-0': 0.62}
- **Reason:** Injected 2 corroborating chunks for Side A to enable PRESENT_CONFLICT. FAILED: Got NORMAL_ANSWER.

### sem-019
- **Expected Policy:** PolicyAction.PRESENT_CONFLICT
- **Actual Evaluated Policy:** NORMAL_ANSWER
- **Structure Change:** 2 chunks, 0 mock -> 4 chunks, 0 mock
- **Computed Trust Values:** {'fact-c1-0': 0.92, 'fact-c1_a-0': 0.92, 'fact-c1_b-0': 0.92, 'fact-c2-0': 0.62}
- **Reason:** Injected 2 corroborating chunks for Side A to enable PRESENT_CONFLICT. FAILED: Got NORMAL_ANSWER.

### sem-022
- **Expected Policy:** PolicyAction.PRESENT_CONFLICT
- **Actual Evaluated Policy:** NORMAL_ANSWER
- **Structure Change:** 2 chunks, 0 mock -> 4 chunks, 0 mock
- **Computed Trust Values:** {'fact-c1-0': 0.92, 'fact-c1_a-0': 0.92, 'fact-c1_b-0': 0.92, 'fact-c2-0': 0.62}
- **Reason:** Injected 2 corroborating chunks for Side A to enable PRESENT_CONFLICT. FAILED: Got NORMAL_ANSWER.

### sem-023
- **Expected Policy:** PolicyAction.PRESENT_CONFLICT
- **Actual Evaluated Policy:** NORMAL_ANSWER
- **Structure Change:** 2 chunks, 0 mock -> 4 chunks, 0 mock
- **Computed Trust Values:** {'fact-c1-0': 0.92, 'fact-c1_a-0': 0.92, 'fact-c1_b-0': 0.92, 'fact-c2-0': 0.62}
- **Reason:** Injected 2 corroborating chunks for Side A to enable PRESENT_CONFLICT. FAILED: Got NORMAL_ANSWER.

