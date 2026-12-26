//! # `keylume_core`
//!
//! Shared Keylume domain types. Implemented in P0.2.
//!
//! - **Crate:** `keylume-core`
//! - **LOC target:** ~100–300 dòng
//! - **Real-time safe:** `Yes`

// === 1. CONSTANTS & DEFAULTS ================================================
/// Giá trị mặc định chuẩn cho tần số tham chiếu A4 (Hz) (`00-master-plan.md` §5).
pub const DEFAULT_A4_HZ: f32 = 440.0;

// === 2. UNIT TESTS ==========================================================
#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn default_a4_reference_is_440_hz() {
        assert_eq!(DEFAULT_A4_HZ, 440.0);
    }
}
