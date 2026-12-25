// SPDX-License-Identifier: GPL-3.0-or-later
//! The finite packaged palettes and the owner's choice among them.
use std::{fmt, iter};

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Scheme {
    Light,
    Dark,
}

impl Scheme {
    pub const ALL: [Self; 2] = [Self::Light, Self::Dark];

    pub fn name(self) -> &'static str {
        match self {
            Self::Light => "light",
            Self::Dark => "dark",
        }
    }
}

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Accent {
    Terracotta,
    Sage,
    Clay,
    Moss,
    Stone,
    Apricot,
}

impl Accent {
    pub const ALL: [Self; 6] = [
        Self::Terracotta,
        Self::Sage,
        Self::Clay,
        Self::Moss,
        Self::Stone,
        Self::Apricot,
    ];

    pub fn name(self) -> &'static str {
        match self {
            Self::Terracotta => "terracotta",
            Self::Sage => "sage",
            Self::Clay => "clay",
            Self::Moss => "moss",
            Self::Stone => "stone",
            Self::Apricot => "apricot",
        }
    }

    pub fn from_name(name: &str) -> Option<Self> {
        Self::ALL.into_iter().find(|accent| accent.name() == name)
    }
}

/// The owner's scheme. `Auto` follows the local hour, as the desktop does.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum SchemeChoice {
    Fixed(Scheme),
    Auto,
}

impl SchemeChoice {
    pub fn from_name(name: &str) -> Option<Self> {
        match name {
            "light" => Some(Self::Fixed(Scheme::Light)),
            "dark" => Some(Self::Fixed(Scheme::Dark)),
            "auto" => Some(Self::Auto),
            _ => None,
        }
    }

    /// `Auto` is light from 07:00 through 18:59 and dark otherwise.
    pub fn at(self, hour: u8) -> Scheme {
        match self {
            Self::Fixed(scheme) => scheme,
            Self::Auto if (7..19).contains(&hour) => Scheme::Light,
            Self::Auto => Scheme::Dark,
        }
    }
}

/// Home appearance, reduced to finite values.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct Appearance {
    pub scheme: SchemeChoice,
    pub accent: Accent,
}

impl Appearance {
    /// Missing and unknown Home values mean the desktop's light terracotta.
    pub fn from_settings(theme: Option<&str>, accent: Option<&str>) -> Self {
        Self {
            scheme: theme
                .and_then(SchemeChoice::from_name)
                .unwrap_or(SchemeChoice::Fixed(Scheme::Light)),
            accent: accent
                .and_then(Accent::from_name)
                .unwrap_or(Accent::Terracotta),
        }
    }

    pub fn palette(self, hour: u8) -> Palette {
        Palette {
            scheme: self.scheme.at(hour),
            accent: self.accent,
        }
    }
}

/// One packaged variant. It can be neither a path nor a foreign theme.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct Palette {
    pub scheme: Scheme,
    pub accent: Accent,
}

impl Palette {
    /// What an image selects before it has an owner.
    pub const FACTORY: Self = Self {
        scheme: Scheme::Light,
        accent: Accent::Terracotta,
    };

    pub fn all() -> impl Iterator<Item = Self> {
        Scheme::ALL
            .into_iter()
            .flat_map(|scheme| Accent::ALL.map(|accent| Self { scheme, accent }))
    }
}

/// A Plymouth theme that this distribution packages and may adopt.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Theme {
    /// Plain `karyo`, which the boot policy adopts first.
    Original,
    Variant(Palette),
}

impl Theme {
    pub fn all() -> impl Iterator<Item = Self> {
        iter::once(Self::Original).chain(Palette::all().map(Self::Variant))
    }

    /// Accept exact packaged names only.
    pub fn from_name(name: &str) -> Option<Self> {
        Self::all().find(|theme| theme.to_string() == name)
    }
}

impl fmt::Display for Theme {
    fn fmt(&self, formatter: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            Self::Original => formatter.write_str("karyo"),
            Self::Variant(Palette { scheme, accent }) => {
                write!(formatter, "karyo-{}-{}", scheme.name(), accent.name())
            }
        }
    }
}
