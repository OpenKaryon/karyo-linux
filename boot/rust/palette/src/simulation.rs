// SPDX-License-Identifier: GPL-3.0-or-later
//! One run over synthetic values, with at most one injected failure.
use std::{error, fmt};

use crate::transition::{
    self, Change, Decision, Marker, Operation, Plan, Refusal, Settled, Snapshot, Status, Step,
};

#[derive(Clone, Debug, PartialEq, Eq)]
pub struct Report {
    /// Steps that were started, including one that failed.
    pub attempted: Vec<Step>,
    pub result: Result<Outcome, Failure>,
    /// What the next run would find.
    pub after: Snapshot,
}

/// Walk one run over `before` and fail at `fault`, if the run gets that far.
///
/// A failed step changes nothing, so `after` also describes a machine that lost
/// power just before that step. A fault at [`Step::Verify`] means that Plymouth
/// accepted the selection but ignored it.
pub fn simulate(operation: Operation, before: Snapshot, fault: Option<Step>) -> Report {
    let mut attempted = Vec::new();
    let mut after = before;
    let result = match transition::plan(operation, &before) {
        Ok(Decision::Settled(settled)) => Ok(Outcome::Settled(settled)),
        Ok(Decision::Due(plan)) => carry_out(&plan, fault, &mut attempted, &mut after),
        Err(refusal) => Err(Failure::Refused(refusal)),
    };
    Report {
        attempted,
        result,
        after,
    }
}

fn carry_out(
    plan: &Plan,
    fault: Option<Step>,
    attempted: &mut Vec<Step>,
    state: &mut Snapshot,
) -> Result<Outcome, Failure> {
    for &step in plan.change.steps() {
        attempted.push(step);
        if fault == Some(step) && step != Step::Verify {
            return Err(Failure::Injected(step));
        }
        match step {
            Step::RecordPending => state.status = Status::Recorded(plan.pending()),
            // An ignored selection leaves the old theme for `Verify` to notice.
            Step::Select if fault == Some(Step::Verify) => {}
            Step::Select => state.current = Some(plan.target),
            Step::Verify if state.current != Some(plan.target) => {
                return Err(Failure::NotSelected);
            }
            Step::Adopt => state.marker = Marker::Adopted(plan.target),
            Step::Verify | Step::Rebuild | Step::Confirm => {}
            Step::RecordComplete => state.status = Status::Recorded(plan.complete()),
        }
    }
    Ok(Outcome::Changed(plan.change))
}

/// An ordinary success, worded as the existing program words it.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Outcome {
    Settled(Settled),
    Changed(Change),
}

impl fmt::Display for Outcome {
    fn fmt(&self, formatter: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            Self::Settled(settled) => write!(formatter, "{settled}"),
            Self::Changed(change) => write!(formatter, "{change}"),
        }
    }
}

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Failure {
    Refused(Refusal),
    /// Plymouth still reports another theme after the selection.
    NotSelected,
    Injected(Step),
}

impl fmt::Display for Failure {
    fn fmt(&self, formatter: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            Self::Refused(refusal) => write!(formatter, "{refusal}"),
            Self::NotSelected => {
                formatter.write_str("Plymouth did not select the requested palette")
            }
            Self::Injected(step) => write!(formatter, "Simulated failure: {step}"),
        }
    }
}

impl error::Error for Failure {}
