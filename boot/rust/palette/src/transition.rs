// SPDX-License-Identifier: GPL-3.0-or-later
//! What one run may change, decided from values that were read beforehand.
use std::{error, fmt};

use crate::palette::{Palette, Theme};
use crate::policy::Policy;

/// Attempts allowed for one unchanged palette.
pub const RETRY_LIMIT: u8 = 3;

/// Who asks for the run.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Operation {
    /// The timer follows the owner.
    Sync,
    /// An image build selects the default palette.
    Factory,
    /// An image build has generated an initramfs and wants it confirmed.
    Confirm,
}

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Medium {
    Installed,
    Live,
}

/// The theme that the package last selected itself.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Marker {
    Absent,
    /// Present, but not the exact name of a packaged theme.
    Unknown,
    Adopted(Theme),
}

/// The follower's own record file.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Status {
    Absent,
    /// Readable, but not an object.
    Unrecognized,
    Recorded(Record),
}

/// The last change as its record describes it. A missing field is the default.
#[derive(Clone, Copy, Debug, Default, PartialEq, Eq)]
pub struct Record {
    pub phase: Phase,
    /// Theme adopted before the change; `None` unless it is a packaged name.
    pub previous: Option<Theme>,
    /// Theme that the change selects; `None` unless it is a packaged name.
    pub desired: Option<Theme>,
    pub attempts: Attempts,
    /// Evidence for people. No decision depends on it.
    pub initramfs: Option<Initramfs>,
}

#[derive(Clone, Copy, Debug, Default, PartialEq, Eq)]
pub enum Phase {
    Pending,
    Complete,
    #[default]
    Unknown,
}

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Attempts {
    Spent(u8),
    /// Present, but not a small whole number.
    Invalid,
}

impl Default for Attempts {
    fn default() -> Self {
        Self::Spent(0)
    }
}

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Initramfs {
    Confirmed,
    LiveOverlaySkipped,
}

/// Everything that one run looks at. The caller has read and decoded it.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct Snapshot {
    pub policy: Policy,
    pub marker: Marker,
    /// Theme that Plymouth reports; `None` for any theme outside the package.
    pub current: Option<Theme>,
    pub status: Status,
    /// Palette chosen in Home; `None` while the owner has no process.
    pub owner: Option<Palette>,
    pub medium: Medium,
    /// Whether the descriptor of the wanted palette is installed.
    pub packaged: bool,
}

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Decision {
    Settled(Settled),
    Due(Plan),
}

/// Decide one run. The checks keep the order of `synchronize()`, because the
/// first one that applies also decides what is reported.
pub fn plan(operation: Operation, snapshot: &Snapshot) -> Result<Decision, Refusal> {
    // The timer leaves a protected machine alone. An image build asked for a
    // definite result, so the same protection is an error there.
    let protect = |settled: Settled, refusal: Refusal| match operation {
        Operation::Sync => Ok(Decision::Settled(settled)),
        Operation::Factory | Operation::Confirm => Err(refusal),
    };

    if snapshot.policy == Policy::Disabled {
        return protect(Settled::Disabled, Refusal::PolicyNotAutomatic);
    }
    let marker = match snapshot.marker {
        Marker::Absent => return protect(Settled::NotAdopted, Refusal::NothingAdopted),
        Marker::Unknown => return Err(Refusal::UnknownMarker),
        Marker::Adopted(theme) => theme,
    };
    let record = match snapshot.status {
        Status::Absent => Record::default(),
        Status::Unrecognized => return Err(Refusal::UnexpectedStatus),
        Status::Recorded(record) => record,
    };

    // Besides the adopted theme, only one that a pending change from it has
    // announced is ours. Everything else is the administrator's choice.
    let announced = |theme: Theme| {
        record.phase == Phase::Pending
            && record.previous == Some(marker)
            && record.desired == Some(theme)
    };
    let current = match snapshot.current {
        Some(theme) if theme == marker || announced(theme) => theme,
        _ => return protect(Settled::AdministratorTheme, Refusal::AdministratorTheme),
    };

    let (change, wanted) = match operation {
        Operation::Sync => (Change::Follow(snapshot.medium), snapshot.owner),
        Operation::Factory => (Change::Factory, Some(Palette::FACTORY)),
        Operation::Confirm => {
            return Ok(Decision::Due(Plan {
                change: Change::Confirm {
                    adopt: announced(current),
                },
                previous: marker,
                target: current,
                attempt: 0,
            }));
        }
    };
    let Some(palette) = wanted else {
        return Ok(Decision::Settled(Settled::WaitingForOwner));
    };
    let target = Theme::Variant(palette);

    // Attempts belong to one unchanged palette. Another choice starts afresh.
    let attempts = if record.desired != Some(target) {
        Attempts::Spent(0)
    } else if record.phase == Phase::Complete && current == target {
        return Ok(Decision::Settled(Settled::AlreadySynchronized));
    } else {
        record.attempts
    };
    let attempt = match attempts {
        Attempts::Spent(spent) if spent < RETRY_LIMIT => spent + 1,
        Attempts::Spent(RETRY_LIMIT) => return Ok(Decision::Settled(Settled::RetryLimit)),
        _ => return Err(Refusal::InvalidAttempts),
    };
    if !snapshot.packaged {
        return Err(Refusal::MissingPalette);
    }
    Ok(Decision::Due(Plan {
        change,
        previous: marker,
        target,
        attempt,
    }))
}

/// Reasons to leave the machine as it is. Such a run succeeds.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Settled {
    Disabled,
    NotAdopted,
    AdministratorTheme,
    WaitingForOwner,
    AlreadySynchronized,
    RetryLimit,
}

impl fmt::Display for Settled {
    fn fmt(&self, formatter: &mut fmt::Formatter<'_>) -> fmt::Result {
        formatter.write_str(match self {
            Self::Disabled => "Administrator disabled automatic appearance",
            Self::NotAdopted => "No adopted Plymouth selection",
            Self::AdministratorTheme => "Preserved administrator Plymouth selection",
            Self::WaitingForOwner => "Waiting for a Home owner process",
            Self::AlreadySynchronized => "Palette is already synchronized",
            Self::RetryLimit => "Unchanged palette retained after three failed attempts",
        })
    }
}

/// Reasons to stop with an error before the first step.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Refusal {
    PolicyNotAutomatic,
    NothingAdopted,
    AdministratorTheme,
    UnknownMarker,
    UnexpectedStatus,
    InvalidAttempts,
    MissingPalette,
}

impl fmt::Display for Refusal {
    fn fmt(&self, formatter: &mut fmt::Formatter<'_>) -> fmt::Result {
        formatter.write_str(match self {
            Self::PolicyNotAutomatic => "Factory palette requires automatic boot appearance",
            Self::NothingAdopted => "Factory palette requires an adopted Plymouth selection",
            Self::AdministratorTheme => "Factory palette cannot replace an administrator selection",
            Self::UnknownMarker => "Unknown adopted selection",
            Self::UnexpectedStatus => "Unexpected boot palette state",
            Self::InvalidAttempts => "Invalid palette retry state",
            Self::MissingPalette => "Selected packaged palette is unavailable",
        })
    }
}

impl error::Error for Refusal {}

/// One due change.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct Plan {
    pub change: Change,
    /// Theme that was adopted before the change.
    pub previous: Theme,
    pub target: Theme,
    /// Number of this attempt; zero for a confirmation, which spends none.
    pub attempt: u8,
}

impl Plan {
    /// What [`Step::RecordPending`] writes.
    pub fn pending(&self) -> Record {
        Record {
            phase: Phase::Pending,
            previous: Some(self.previous),
            desired: Some(self.target),
            attempts: Attempts::Spent(self.attempt),
            initramfs: None,
        }
    }

    /// What [`Step::RecordComplete`] writes. It forgets the spent attempts.
    pub fn complete(&self) -> Record {
        Record {
            phase: Phase::Complete,
            desired: Some(self.target),
            initramfs: match self.change {
                Change::Follow(Medium::Installed) => Some(Initramfs::Confirmed),
                Change::Follow(Medium::Live) => Some(Initramfs::LiveOverlaySkipped),
                Change::Factory | Change::Confirm { .. } => None,
            },
            ..Record::default()
        }
    }
}

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Change {
    /// Select the owner's palette.
    Follow(Medium),
    /// Select the factory palette. The caller then rebuilds and confirms.
    Factory,
    /// Confirm the selected theme. `adopt` also finishes a change that was
    /// interrupted between its selection and its adoption.
    Confirm { adopt: bool },
}

impl Change {
    /// Steps in order. The pending record always precedes the selection, so the
    /// next run can tell an interrupted change from an administrator's choice.
    pub fn steps(self) -> &'static [Step] {
        use Step::*;
        match self {
            Self::Follow(Medium::Installed) => &[
                RecordPending,
                Select,
                Verify,
                Adopt,
                Rebuild,
                Confirm,
                RecordComplete,
            ],
            // The live medium keeps the initramfs that it was built with.
            Self::Follow(Medium::Live) => &[RecordPending, Select, Verify, Adopt, RecordComplete],
            Self::Factory => &[RecordPending, Select, Verify, Adopt],
            Self::Confirm { adopt: false } => &[Confirm, RecordComplete],
            Self::Confirm { adopt: true } => &[Confirm, Adopt, RecordComplete],
        }
    }
}

impl fmt::Display for Change {
    fn fmt(&self, formatter: &mut fmt::Formatter<'_>) -> fmt::Result {
        formatter.write_str(match self {
            Self::Follow(Medium::Installed) => "Home palette synchronized and initramfs confirmed",
            Self::Follow(Medium::Live) => "Home palette synchronized in the live overlay",
            Self::Factory => "Factory palette selected; caller must generate and confirm initramfs",
            Self::Confirm { .. } => "Selected palette is present in generated initramfs images",
        })
    }
}

/// One effect of a change. A run ends at the first step that fails.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Step {
    RecordPending,
    Select,
    /// Ask Plymouth again which theme is selected.
    Verify,
    Adopt,
    Rebuild,
    Confirm,
    RecordComplete,
}

impl fmt::Display for Step {
    fn fmt(&self, formatter: &mut fmt::Formatter<'_>) -> fmt::Result {
        formatter.write_str(match self {
            Self::RecordPending => "pending",
            Self::Select => "select",
            Self::Verify => "verify",
            Self::Adopt => "adopt",
            Self::Rebuild => "rebuild",
            Self::Confirm => "confirm",
            Self::RecordComplete => "complete",
        })
    }
}
