// SPDX-License-Identifier: GPL-3.0-or-later
//! Shadow model of the boot palette policy in `boot/boot_palette_sync.py`.
//!
//! Everything here is computation over typed values. The caller describes a
//! machine as a [`Snapshot`], [`plan`] decides what one run would do, and
//! [`simulate`] walks that decision over the same values. Nothing reads, writes
//! or starts anything on a real system.
#![forbid(unsafe_code)]

mod palette;
mod policy;
mod simulation;
mod transition;

#[cfg(test)]
mod tests;

pub use palette::{Accent, Appearance, Palette, Scheme, SchemeChoice, Theme};
pub use policy::{Policy, PolicyError};
pub use simulation::{simulate, Failure, Outcome, Report};
pub use transition::{
    plan, Attempts, Change, Decision, Initramfs, Marker, Medium, Operation, Phase, Plan, Record,
    Refusal, Settled, Snapshot, Status, Step, RETRY_LIMIT,
};
