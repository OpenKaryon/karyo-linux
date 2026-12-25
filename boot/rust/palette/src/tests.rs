// SPDX-License-Identifier: GPL-3.0-or-later
//! Deterministic checks over synthetic values and the table shared with Python.
use std::collections::BTreeSet;

use crate::*;

const TABLE: &str = include_str!("../parity_cases.txt");

const MOSS: Palette = Palette {
    scheme: Scheme::Dark,
    accent: Accent::Moss,
};

/// An installed machine whose owner has just chosen another palette.
const DUE: Snapshot = Snapshot {
    policy: Policy::Automatic,
    marker: Marker::Adopted(Theme::Original),
    current: Some(Theme::Original),
    status: Status::Absent,
    owner: Some(MOSS),
    medium: Medium::Installed,
    packaged: true,
};

/// An installed change goes through every step there is.
fn every_step() -> &'static [Step] {
    Change::Follow(Medium::Installed).steps()
}

/// Keyword and remainder of each table line that is not blank or a comment.
fn records() -> impl Iterator<Item = (&'static str, &'static str)> {
    TABLE.lines().map(str::trim).filter_map(|line| {
        let (keyword, rest) = line.split_once(' ').unwrap_or((line, ""));
        let meaningful = !line.is_empty() && !line.starts_with('#');
        meaningful.then_some((keyword, rest.trim()))
    })
}

fn values(wanted: &'static str) -> impl Iterator<Item = &'static str> {
    records()
        .filter(move |(keyword, _)| *keyword == wanted)
        .map(|(_, rest)| rest)
}

/// The ending that a table line states, in the same form as `wording`.
fn stated(keyword: &str, text: &str) -> Option<String> {
    match keyword {
        "ok" | "idle" => Some(format!("ok {text}")),
        "error" | "refused" => Some(format!("error {text}")),
        _ => None,
    }
}

fn wording(result: &Result<Outcome, Failure>) -> String {
    match result {
        Ok(outcome) => format!("ok {outcome}"),
        Err(failure) => format!("error {failure}"),
    }
}

/// One run of the table, on a new machine or on the one that ran before.
#[derive(Default)]
struct Case {
    name: &'static str,
    given: Vec<&'static str>,
    steps: &'static str,
    ending: String,
    after: Vec<&'static str>,
}

/// Every run of the table in order.
fn cases() -> Vec<Case> {
    let mut baseline: Vec<&'static str> = Vec::new();
    let mut cases: Vec<Case> = Vec::new();
    for (keyword, rest) in records() {
        let words = rest.split_whitespace();
        match keyword {
            "theme" | "select" | "text" | "policy" => {}
            "baseline" => baseline.extend(words),
            // The baseline sets every value, so a case forgets the run before it.
            "case" => cases.push(Case {
                name: rest,
                given: baseline.clone(),
                ..Case::default()
            }),
            // Only the failure ends with its run. Everything else carries over.
            "then" => cases.push(Case {
                name: rest,
                given: vec!["fails=nothing"],
                ..Case::default()
            }),
            _ => {
                let case = cases.last_mut().expect("a case line comes first");
                match keyword {
                    "given" => case.given.extend(words),
                    "steps" => case.steps = rest,
                    "after" => case.after.extend(words.filter(|word| *word != "unchanged")),
                    _ => case.ending = stated(keyword, rest).expect(keyword),
                }
            }
        }
    }
    cases
}

#[derive(Clone, Copy)]
struct Run {
    operation: Operation,
    state: Snapshot,
    fault: Option<Step>,
}

impl Run {
    fn set(&mut self, assignments: &[&str]) {
        for assignment in assignments {
            let (key, value) = assignment.split_once('=').expect(assignment);
            match key {
                "operation" => {
                    self.operation = match value {
                        "sync" => Operation::Sync,
                        "factory" => Operation::Factory,
                        "confirm" => Operation::Confirm,
                        _ => panic!("{assignment}"),
                    }
                }
                "policy" => {
                    let text = format!("KARYO_BOOT_APPEARANCE={value}\n");
                    self.state.policy = Policy::from_text(&text).expect(assignment);
                }
                "marker" => {
                    self.state.marker = match value {
                        "none" => Marker::Absent,
                        _ => Theme::from_name(value).map_or(Marker::Unknown, Marker::Adopted),
                    }
                }
                "theme" => self.state.current = Theme::from_name(value),
                "status" => self.state.status = status(value),
                "owner" => {
                    self.state.owner = match Theme::from_name(value) {
                        Some(Theme::Variant(palette)) => Some(palette),
                        _ => None,
                    }
                }
                "medium" => {
                    self.state.medium = match value {
                        "installed" => Medium::Installed,
                        "live" => Medium::Live,
                        _ => panic!("{assignment}"),
                    }
                }
                "packaged" => self.state.packaged = value == "yes",
                "fails" => {
                    let mut steps = every_step().iter().copied();
                    self.fault = steps.find(|step| step.to_string() == value);
                }
                _ => panic!("{assignment}"),
            }
        }
    }
}

fn status(value: &str) -> Status {
    match value {
        "none" => return Status::Absent,
        "list" => return Status::Unrecognized,
        _ => {}
    }
    let mut fields = value.split(':');
    let mut field = || fields.next().unwrap_or("-");
    Status::Recorded(Record {
        phase: match field() {
            "pending" => Phase::Pending,
            "complete" => Phase::Complete,
            _ => Phase::Unknown,
        },
        previous: Theme::from_name(field()),
        desired: Theme::from_name(field()),
        attempts: match field() {
            "-" => Attempts::Spent(0),
            count => count
                .parse::<u8>()
                .map_or(Attempts::Invalid, Attempts::Spent),
        },
        initramfs: match field() {
            "confirmed" => Some(Initramfs::Confirmed),
            "live-overlay-skipped" => Some(Initramfs::LiveOverlaySkipped),
            _ => None,
        },
    })
}

#[test]
fn names_and_choices_match_the_table() {
    let listed: Vec<&str> = values("theme").collect();
    let packaged: Vec<String> = Palette::all()
        .map(|palette| Theme::Variant(palette).to_string())
        .collect();
    assert_eq!(packaged, listed);

    let present = |value: &'static str| (value != "-").then_some(value);
    for choice in values("select") {
        let fields: Vec<&'static str> = choice.split_whitespace().collect();
        let [theme, accent, hour, name] = fields[..] else {
            panic!("{choice}");
        };
        let appearance = Appearance::from_settings(present(theme), present(accent));
        let palette = appearance.palette(hour.parse().expect(choice));
        assert_eq!(Theme::Variant(palette).to_string(), name, "{choice}");
    }
}

#[test]
fn only_exact_packaged_names_are_known() {
    for theme in Theme::all() {
        assert_eq!(Theme::from_name(&theme.to_string()), Some(theme));
    }
    for name in [
        "",
        "text",
        "Karyo",
        "karyo ",
        "../karyo",
        "karyo-dark",
        "karyo-auto-moss",
        "karyo-dark-moss/..",
    ] {
        assert_eq!(Theme::from_name(name), None, "{name}");
    }
}

#[test]
fn policy_text_reads_as_the_table_says() {
    let mut lines: Vec<&'static str> = Vec::new();
    for (keyword, rest) in records() {
        match keyword {
            "text" => lines.push(rest),
            "policy" => {
                let mut text = lines.join("\n");
                lines.clear();
                for (name, character) in [
                    ("{tab}", "\t"),
                    ("{cr}", "\r"),
                    ("{ff}", "\u{c}"),
                    ("{ls}", "\u{2028}"),
                    ("{us}", "\u{1f}"),
                ] {
                    text = text.replace(name, character);
                }
                let reading = match Policy::from_text(&text) {
                    Ok(Policy::Automatic) => "automatic".to_owned(),
                    Ok(Policy::Disabled) => "disabled".to_owned(),
                    Err(error) => format!("error {error}"),
                };
                assert_eq!(reading, rest, "{text:?}");
            }
            _ => {}
        }
    }
    assert!(lines.is_empty(), "text without a policy line");
}

#[test]
fn runs_end_as_the_table_says() {
    let mut run = Run {
        operation: Operation::Sync,
        state: DUE,
        fault: None,
    };
    for case in cases() {
        run.set(&case.given);
        let mut expected = run;
        expected.set(&case.after);
        let report = simulate(run.operation, run.state, run.fault);

        let attempted: Vec<String> = report.attempted.iter().map(Step::to_string).collect();
        assert_eq!(attempted.join(" "), case.steps, "{}", case.name);
        assert_eq!(wording(&report.result), case.ending, "{}", case.name);
        assert_eq!(report.after, expected.state, "{}", case.name);

        // A trace goes on from what this run really left.
        run.state = report.after;
    }
}

#[test]
fn a_failing_palette_rests_after_three_attempts() {
    // A pending record that cannot be written stops the run before any change.
    for &fault in every_step()
        .iter()
        .filter(|step| **step != Step::RecordPending)
    {
        let mut state = DUE;
        for attempt in 1..=RETRY_LIMIT {
            let report = simulate(Operation::Sync, state, Some(fault));
            assert!(report.result.is_err(), "{fault}");
            state = report.after;
            let Status::Recorded(record) = state.status else {
                panic!("{fault}");
            };
            assert_eq!(record.phase, Phase::Pending, "{fault}");
            assert_eq!(record.attempts, Attempts::Spent(attempt), "{fault}");
        }

        let rested = simulate(Operation::Sync, state, None);
        assert_eq!(rested.result, Ok(Outcome::Settled(Settled::RetryLimit)));
        assert_eq!(rested.after, state);

        state.owner = Some(Palette::FACTORY);
        let changed = simulate(Operation::Sync, state, None);
        let follow = Change::Follow(Medium::Installed);
        assert_eq!(changed.result, Ok(Outcome::Changed(follow)));
    }
}

#[test]
fn the_next_run_recovers_from_any_single_failure() {
    for adopted in Theme::all() {
        for palette in Palette::all() {
            for &fault in every_step() {
                let before = Snapshot {
                    marker: Marker::Adopted(adopted),
                    current: Some(adopted),
                    owner: Some(palette),
                    ..DUE
                };
                let failed = simulate(Operation::Sync, before, Some(fault)).after;
                let after = simulate(Operation::Sync, failed, None).after;
                let target = Theme::Variant(palette);
                assert_eq!(after.marker, Marker::Adopted(target), "{fault}");
                assert_eq!(after.current, Some(target), "{fault}");

                let settled = simulate(Operation::Sync, after, None).result;
                let unchanged = Outcome::Settled(Settled::AlreadySynchronized);
                assert_eq!(settled, Ok(unchanged), "{fault}");
            }
        }
    }
}

/// Take one digit of `number`, with the values as its base.
fn pick<T: Copy>(number: &mut usize, values: &[T]) -> T {
    let value = values[*number % values.len()];
    *number /= values.len();
    value
}

/// Every combination of a few telling values for each field.
fn snapshots() -> impl Iterator<Item = Snapshot> {
    let themes = [
        None,
        Some(Theme::Original),
        Some(Theme::Variant(MOSS)),
        Some(Theme::Variant(Palette::FACTORY)),
    ];
    let markers = [
        Marker::Adopted(Theme::Original),
        Marker::Adopted(Theme::Variant(MOSS)),
        Marker::Absent,
        Marker::Unknown,
    ];
    let attempts = [
        Attempts::Spent(0),
        Attempts::Spent(RETRY_LIMIT - 1),
        Attempts::Spent(RETRY_LIMIT),
        Attempts::Invalid,
    ];
    (0_usize..).map_while(move |mut number| {
        let rest = &mut number;
        let record = Record {
            phase: pick(rest, &[Phase::Pending, Phase::Complete, Phase::Unknown]),
            previous: pick(rest, &themes),
            desired: pick(rest, &themes),
            attempts: pick(rest, &attempts),
            initramfs: None,
        };
        let statuses = [
            Status::Recorded(record),
            Status::Absent,
            Status::Unrecognized,
        ];
        let snapshot = Snapshot {
            policy: pick(rest, &[Policy::Automatic, Policy::Disabled]),
            marker: pick(rest, &markers),
            current: pick(rest, &themes),
            status: pick(rest, &statuses),
            owner: pick(rest, &[Some(MOSS), Some(Palette::FACTORY), None]),
            medium: pick(rest, &[Medium::Installed, Medium::Live]),
            packaged: pick(rest, &[true, false]),
        };
        // A remainder means that every combination has been produced.
        (number == 0).then_some(snapshot)
    })
}

/// When a run may touch the machine at all, stated apart from `plan`.
fn may_change(state: &Snapshot) -> bool {
    let Marker::Adopted(marker) = state.marker else {
        return false;
    };
    let announced = match state.status {
        Status::Recorded(record) => {
            record.phase == Phase::Pending
                && record.previous == Some(marker)
                && record.desired == state.current
        }
        _ => false,
    };
    state.policy == Policy::Automatic
        && state.current.is_some()
        && (state.current == Some(marker) || announced)
}

/// Only the marker, theme and record may differ. The record names every newly
/// selected theme, the marker follows the selection, and a count stays bounded.
fn is_accounted_for(before: &Snapshot, after: &Snapshot) -> bool {
    let inputs = Snapshot {
        marker: before.marker,
        current: before.current,
        status: before.status,
        ..*after
    };
    let record = match after.status {
        Status::Recorded(record) => record,
        _ => Record::default(),
    };
    let bounded = matches!(record.attempts, Attempts::Spent(0..=RETRY_LIMIT));
    inputs == *before
        && (after.current == before.current || after.current == record.desired)
        && (after.marker == before.marker
            || after.current.map(Marker::Adopted) == Some(after.marker))
        && (after.status == before.status || bounded)
}

#[test]
fn every_state_and_failure_stays_within_the_policy() {
    let mut endings: Vec<Result<Outcome, Failure>> = Vec::new();
    for before in snapshots() {
        for operation in [Operation::Sync, Operation::Factory, Operation::Confirm] {
            let report = simulate(operation, before, None);
            if !endings.contains(&report.result) {
                endings.push(report.result);
            }
            if report.attempted.is_empty() {
                assert_eq!(report.after, before, "{operation:?}");
                continue;
            }
            assert!(may_change(&before), "{operation:?} {before:?}");
            for fault in report.attempted.into_iter().map(Some).chain([None]) {
                let after = simulate(operation, before, fault).after;
                let accounted = is_accounted_for(&before, &after);
                assert!(accounted, "{operation:?} {fault:?} {before:?}");
            }
        }
    }

    // Six reasons to settle, seven refusals and five kinds of change. The table
    // must compare the wording of each of them with Python.
    assert_eq!(endings.len(), 6 + 7 + 5, "{endings:?}");
    let listed: BTreeSet<String> = records()
        .filter_map(|(keyword, text)| stated(keyword, text))
        .collect();
    for ending in &endings {
        let text = wording(ending);
        assert!(listed.contains(&text), "{text}");
    }
}
