// SPDX-License-Identifier: GPL-3.0-or-later
//! The administrator's `KARYO_BOOT_APPEARANCE` setting.
use std::{error, fmt, str::Chars};

/// Whether the administrator lets the boot palette follow the owner.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Policy {
    Automatic,
    Disabled,
}

impl Policy {
    /// Read the text of the policy file. A missing file is read as `""`.
    ///
    /// Nothing is expanded or executed, and the last assignment wins. Every
    /// value other than exactly `auto` is an opt-out.
    pub fn from_text(text: &str) -> Result<Self, PolicyError> {
        let mut policy = Self::Automatic;
        for line in text.split(ends_line) {
            let line = line.trim_start_matches(is_space);
            let line = match line.strip_prefix("export") {
                Some(rest) if rest.starts_with([' ', '\t']) => rest.trim_start_matches(is_space),
                _ => line,
            };
            if line.starts_with("KARYO_BOOT_APPEARANCE=") {
                policy = match only_word(line)?.as_str() {
                    "KARYO_BOOT_APPEARANCE=auto" => Self::Automatic,
                    _ => Self::Disabled,
                };
            }
        }
        Ok(policy)
    }
}

/// An assignment that cannot be read. It is an error rather than an opt-out.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum PolicyError {
    ExtraWords,
    OpenQuote,
    OpenEscape,
}

impl fmt::Display for PolicyError {
    fn fmt(&self, formatter: &mut fmt::Formatter<'_>) -> fmt::Result {
        formatter.write_str(match self {
            Self::ExtraWords => "Unsupported KARYO_BOOT_APPEARANCE assignment",
            Self::OpenQuote => "No closing quotation",
            Self::OpenEscape => "No escaped character",
        })
    }
}

impl error::Error for PolicyError {}

/// Line ends of Python's `str.splitlines()`. CR LF gives one more empty line
/// here, which assigns nothing.
fn ends_line(character: char) -> bool {
    matches!(
        character,
        '\n'..='\r' | '\u{1c}'..='\u{1e}' | '\u{85}' | '\u{2028}' | '\u{2029}'
    )
}

/// What Python's `str.lstrip()` removes within a line. Rust does not count the
/// unit separator as white space.
fn is_space(character: char) -> bool {
    character.is_whitespace() || character == '\u{1f}'
}

/// The only word of an assignment, read as `shlex.split(line, comments=True)`
/// does. Unlike in a shell, `#` starts a comment even inside a word.
fn only_word(line: &str) -> Result<String, PolicyError> {
    let mut word = String::new();
    let (mut ended, mut extra) = (false, false);
    let mut rest = line.chars();
    while let Some(next) = rest.next() {
        if matches!(next, ' ' | '\t') {
            ended = true;
            continue;
        }
        if next == '#' {
            break;
        }
        extra |= ended;
        match next {
            '\'' | '"' => unquote(next, &mut rest, &mut word)?,
            '\\' => word.push(rest.next().ok_or(PolicyError::OpenEscape)?),
            _ => word.push(next),
        }
    }
    if extra {
        Err(PolicyError::ExtraWords)
    } else {
        Ok(word)
    }
}

/// Append what `quote` encloses. Only double quotes know an escape, and only
/// for themselves and the backslash.
fn unquote(quote: char, rest: &mut Chars<'_>, word: &mut String) -> Result<(), PolicyError> {
    while let Some(next) = rest.next() {
        if next == quote {
            return Ok(());
        }
        if next == '\\' && quote == '"' {
            let escaped = rest.next().ok_or(PolicyError::OpenEscape)?;
            if !matches!(escaped, '"' | '\\') {
                word.push('\\');
            }
            word.push(escaped);
        } else {
            word.push(next);
        }
    }
    Err(PolicyError::OpenQuote)
}
