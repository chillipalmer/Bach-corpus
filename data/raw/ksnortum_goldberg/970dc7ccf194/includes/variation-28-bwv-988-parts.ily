%...+....1....+....2....+....3....+....4....+....5....+....6....+....7....+....

\version "2.24.0"
\language "english"

\include "global-variables.ily"

%%% Positions and shapes %%%

beamPositionsA = \once \override Beam.positions = #'(4 . 3)
beamPositionsB = \once \override Beam.positions = #'(2.5 . 0.5)
beamPositionsC = \once \override Beam.positions = #'(3.5 . 2.5)
beamPositionsD = \once \override Beam.positions = #'(4.5 . 3.5)
beamPositionsE = \once \override Beam.positions = #'(-5 . -2.5)
beamPositionsF = \once \override Beam.positions = #'(0.5 . 2.5)

%%% Music %%%

global = {
  \time 3/4
  \key g \major
}

rightHandUpper = \relative {
  \repeat volta 2 {
    \voiceOne b''16 r r8  d16 r r8  g,16 r r8 |
    a16 r r8  d16 r r8  fs,16 r r8 |
    g16 r r8  b16 r r8  a16 r r8 |
    fs16 r r8  cs'16 r r8  d16 r r8 |
    \oneVoice g,8 g,, a e'' \voiceOne f d |
    e8 a,, b fs''! s a |
    b8 \clef bass a,, b e, fs r |
    r8 \clef treble c''' b a g fs |
    
    \barNumberCheck 9
    << { b16 } \new Voice { \voiceThree <d, g> } >> g fs g  \oneVoice e b a b
      g b e g |
    a16 fs e fs  \beamPositionsD d a g a  \beamPositionsE fs a d fs |
    g16 e ds e  b g fs g  e g b d |
    \beamPositionsA cs16 g fs g  e cs b cs  \beamPositionsF a cs e g |
    \voiceOne fs16 r r8  g16 r r8  a16 r r8 |
    b16 r r8  a16 r r8  g16 r r8 |
    a16 r r8  b16 r r8  a16 r r8 |
    \oneVoice fs16 d cs d  \clef bass a fs e fs  d4 |
  }
  \repeat volta 2 {
    \barNumberCheck 17
    \clef treble fs'16 a g a  d fs e fs  a fs c a |
    b16 d c d  g b a b  d b f d |
    e8 b c ds, e g, |
    fs8 e'' ds16 fs e fs  a fs ds fs |
    \voiceOne r32 g a g a g a g  r g a g a g a g  r g a g a g a g |
    r32 g a g a g a g  r g a g a g a g  r g a g a g a g |
    r32 g a g a g a g  r g a g a g a g  r fs g fs g fs g fs |
    \oneVoice e16 g, fs g  b e ds e  g32( f e16) f32( e d16) |
    
    \barNumberCheck 25
    e8 e, ds d cs e' |
    d8 d, cs c b d' |
    \voiceOne r32 c d c d c d c  r c d c d c d c  r c d c d c d c |
    r32 c d c d c d c  r c d c d c d c  r c d c d c d c |
    b16 r r8  c16 r r8  d16 r r8 |
    \oneVoice e, e' f fs g gs |
    a16 fs, e fs  g! b a b  c a fs d |
    g16 b a b  d g fs g  b4 | \fermataOverBarline
  }
}

rightHandLower = \relative {
  \repeat volta 2 {
    \voiceFour r32 d'' e d e d e d  r d e d e d e d  r d e d e d e d |
    r32 d e d e d e d  r d e d e d e d  r d e d e d e d |
    r32 d e d e d e d  r d e d e d e d  r cs d cs d cs d cs |
    r32 d e d e d e d  r d e d e d e d  r d e d e d e d |
    s2 s8 b |
    c8 s4. g'8 cs, |
    d8 \clef bass fs,, g cs, d d, |
    g8 \clef treble e''' d c b << { c } \new Voice { \voiceTwo a } >> |
    
    \barNumberCheck 9
    b16 s8. s2 |
    s2. * 3 |
    s32 d, e d e d e d  s d e d e d e d  s d e d e d e d |
    s32 d e d e d e d  s d e d e d e d  s d e d e d e d |
    s32 d e d e d e d  s d e d e d e d  s cs d cs d cs d cs |
    s2. |
  }
  \repeat volta 2 {
    \barNumberCheck 17
    s2. * 4 |
    b'16 r r8  cs16 r r8  ds16 r r8 |
    e16 r r8  ds16 r r8  e16 r r8 |
    cs16 r r8  b16 r r8  a16 r r8 |
    s2. |
    
    \barNumberCheck 25
    s2. * 2 |
    e16 r r8  d16 r r8  e16 r r8 |
    fs16 r r8  e16 r r8  fs16 r r8 |
    s32 g a g a g a g  s fs g fs g fs g fs  s f g f g f g f |
    s2. * 3 |
  }
}

rightHand = {
  \global
  \beamQuarterNotes.34
  <<
    \new Voice \rightHandUpper
    \new Voice \rightHandLower
  >>
}

leftHandUpper = \relative {
  \repeat volta 2 {
    s2. * 4 |
    \voiceThree \clef treble 
    r32 g' a g a g a g  r g a g a g a g  r g a g a g a g |
    r32 g a g a g a g  r g a g a g a g  r g a g a g a g |
    r32 g a g a g a g  r g a g a g a g  r fs g fs g fs g fs |
    r32 g a g a g a g  r g a g a g a g  r g a g a g a g |
    
    \barNumberCheck 9
    r4 s2 |
    s2. * 3 |
    \clef bass 
    r32 fs, g fs g fs g fs  r fs g fs g fs g fs  r fs g fs g fs g fs |
    r32 fs g fs g fs g fs  r fs g fs g fs g fs  r fs g fs g fs g fs |
    r32 fs g fs g fs g fs  r fs g fs g fs g fs  r e fs e fs e fs e |
    s2. |
  }
  \repeat volta 2 {
    \barNumberCheck 17
    s2. * 4 |
    \clef treble 
    r32 e' fs e fs e fs e  r e fs e fs e fs e  r e fs e fs e fs e |
    r32 e fs e fs e fs e  r e fs e fs e fs e  r e fs e fs e fs e |
    r32 e fs e fs e fs e  r e fs e fs e fs e  r ds e ds e ds e ds |
    s2. |
    
    \barNumberCheck 25
    r32 g a g a g a g  r g a g a g a g  r g a g a g a g |
    r32 g a g a g a g  r g a g a g a g  r g a g a g a g |
    s2. * 3 |
    \clef bass r32 c, d c d c d c  r b c b c b c b  r bf c bf c bf c bf |
    s2. * 2 |
  }
}

leftHandLower = \relative {
  \repeat volta 2 {
    g8 b' a fs, e g' |
    fs,8 a' g e, d fs' |
    e,8 g' fs g, a e' |
    d,8 fs' e g, fs c'! |
    \clef treble \voiceTwo b16 r r8  c16 r r8  d16 r r8 |
    c16 r r8  d16 r r8  e16 r r8 |
    d16 r r8  e16 r r8  a,16 r r8 |
    b16 r r8  c16 r r8  d16 r r8 |
    
    \barNumberCheck 9
    \oneVoice g,16 b a b  e g fs g  b g e cs |
    fs,16 a g a  d fs e fs  a fs d b |
    e,16 g fs g  b e ds e  g e b g |
    a e' d! e  g a g a  \beamPositionsB g e cs a |
    \clef bass \voiceTwo d,16 r r8  b16 r r8  a16 r r8 |
    g16 r r8  a16 r r8  b16 r r8 |
    a16 r r8  g16 r r8  a16 r r8 |
    \oneVoice d,16 fs e fs  a d cs d  fs4 |
  }
  \repeat volta 2 {
    \barNumberCheck 17
    d'8 e, fs c' d, \clef treble fs' |
    g a, b f' g, b' |
    \beamPositionsC c16 g f g  e c b c  a c e a |
    ds,16 b as b  \clef bass fs ds cs ds  b ds fs a |
    \clef treble \voiceTwo g16 r r8  a16 r r8  b16 r r8 |
    c16 r r8  b16 r r8  c16 r r8 |
    as16 r r8  b16 r r8  b16 r r8 |
    \oneVoice e,16 e' ds e  b g fs g  e g b d |
    
    \barNumberCheck 25
    \voiceTwo c16 r r8  b16 r r8  a16 r r8 |
    b16 r r8  a16 r r8  g16 r r8 |
    \oneVoice a8 e'' f fs g \clef bass a,, |
    d,8 \clef treble fs'' g gs a \clef bass d,, |
    g,8 g, af a bf b |
    \voiceTwo c16 r r8  d16 r r8  e16 r r8 |
    \oneVoice fs16 d' c d  b! g fs g  d fs a c |
    b16 g fs g  d b a b  g4 | \fermataUnderBarline
  }
}

leftHand = {
  \global
  \beamQuarterNotes.34
  \clef bass
  <<
    \new Voice \leftHandUpper
    \new Voice \leftHandLower
  >>
}

forceBreaks = {
  % page 1
  s2. * 2 \break
  s2. * 2 \break
  s2. * 2 \break
  s2. * 2 \break
  s2. * 2 \pageBreak
  
  % page 2
  s2. * 2 \break
  s2. * 2 \break
  s2. * 2 \break
  s2. * 3 \break
  s2. * 2 \pageBreak
  
  % page 3
  s2. * 2 \break
  s2. * 2 \break
  s2. * 2 \break
  s2. * 2 \break
}

varTwentyEightNotes =
\score {
  \header {
    piece = \markup \large \bold "VARIATIO 28 a 2 Clav."
  }
  \keepWithTag layout  
  \new PianoStaff \with {
    \override StaffGrouper.staff-staff-spacing.padding = 2
  } <<
    \new Staff = "upper" \rightHand
    \new Staff = "lower" \leftHand
    \new Devnull \forceBreaks
  >>
  \layout {}
}

\include "articulate.ly"

varTwentyEightMidi =
\book {
  \bookOutputName "variation-28-bwv-988"
  \score {
    \keepWithTag midi
    \articulate <<
      \new Staff = "upper" << \rightHand >>
      \new Staff = "lower" << \leftHand >>
    >>
    \midi {
      \tempo 4 = 80
    }
  }
}
