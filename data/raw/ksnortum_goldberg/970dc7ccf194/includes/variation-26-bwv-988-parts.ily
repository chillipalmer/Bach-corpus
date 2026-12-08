%...+....1....+....2....+....3....+....4....+....5....+....6....+....7....+....

%% The durations "8. 16" in 3/4 time pose a problem, because it seems from the
%% performances I heard that they are to be played with a triplet feel rather
%% than strictly.  So that the 16th notes line up with the triplets above,
%% each 8. duration is shortened by 8/9 and the 16 is lengthened by 4/3.

\version "2.24.0"
\language "english"

\include "global-variables.ily"
\include "force-initial-clef.ily"

global = {
  \time 3/4
  \key g \major
}

rightHandUpper = \relative {
  \repeat volta 2 {
    \scaleDurations 2/3 {
      g16 a g d e fs  g fs g a g a  b a b c b cs |
      \clef treble d16 e d a b cs  d cs d e d e  fs e fs g e fs |
      g16 a g b, e fs  g fs g a g a  b a b cs b cs |
      d16 e d a b cs  d cs d e d e  fs e fs g e fs |
      g16 fs g d c! d  b g fs! g b d  f e f d b d |
      e16 d e c b c  g e d e g b  e d e c a c |
      d16 c d a g a  fs d cs d fs a  c! b c a fs a |
      b16 a b g fs g  d b a b d g  b g fs g b d |
    }
    
    \barNumberCheck 9
    \unset Staff.timeSignatureFraction
    \time 3/4
    \voiceOne g8.*8/9 fs32*4/3 e  d4 r8 b' |
    a4 a r8 a |
    a4 g r8 g |
    g8.*8/9 e16*4/3 \appoggiatura { b8 } a4 r8 g' |
    g8.*8/9 e16*4/3 \appoggiatura { e8 } fs4 r8 a |
    b8.*8/9 fs16*4/3 \appoggiatura { fs8 } g4 r8 g |
    g4 cs, r8 a |
    a8.*8/9 e16*4/3 \appoggiatura { e8 } fs4 r |
  }
  \repeat volta 2 {
    \barNumberCheck 17
    \set Staff.timeSignatureFraction = 18/16
    \scaleDurations 2/3 {
      \oneVoice a'16 g a d c b  a b a g a g  fs g fs e fs e |
      d16 c d g fs e  d e d c d c  b c b a b a |
      g16 fs g b a g  fs g fs e fs e  ds e ds cs ds cs |
      \clef bass b16 as b e ds cs  b c b a b a  g a g fs g fs |
      e16 ds e b' a b  g fs g \clef treble b e fs  g fs g e ds e |
      c16 b c e d! e  a, gs a c f a  c b c a f a |
      ds,16 cs ds fs! e fs  b, as b ds fs g  a! g a fs ds fs |
      g16 fs g b a b  e, ds e g b ds  e c b a g fs |
    }
    
    \barNumberCheck 25
    \unset Staff.timeSignatureFraction
    \time 3/4
    \voiceOne e8 r r8*8/9 r16*8/9 g'!16*4/3 \grace { g8 } fs!8.*8/9 e16*4/3 |
    \grace { e8 } d4~ d8.*8/9 f16*4/3 \grace{ f8 } e8.*8/9 d16*4/3 |
    \grace { d8 } c2~ c8.*8/9 c16*4/3 |
    \set Staff.timeSignatureFraction = 18/16
    \scaleDurations 2/3 {
      c8 s4  fs,16 e fs g fs g  a g a b g a |
      b16 c b fs g a  b a b c b c  d c d e c d |
      e16 f e b c d  \oneVoice e d e fs e fs  g fs g a fs g |
      a16 b a fs g a  b a b d c b  a g fs e d c |
      b16 a g fs g d  b8 r r  r4. | \fermataOverBarline
    }
  }
}

rightHandLower = \relative {
  \repeat volta 2 {
    s2. * 8 |
    
    \barNumberCheck 9
    \voiceFour b'4 b r8 g' |
    g8.*8/9 e16*4/3 fs4\mordent r8 c! |
    b8.*8/9 ds16*4/3 e4\mordent r8 e |
    a,8.*8/9 cs16*4/3 e,4 r8 cs' |
    cs4 d r8 d |
    d4 d r8 e |
    a,8.*8/9 g32*4/3 fs \appoggiatura { fs8 } e4 r8 a, |
    d4 d r |
  }
  \repeat volta 2 {
    \barNumberCheck 17
    s2. * 8 |
    
    \barNumberCheck 25
    r8*8/9 c16*8/9\rest gs'16*4/3 a8.*8/9 b16*4/3 c4~ |
    c8.*8/9 fs,16*4/3 g8.*8/9 a16*4/3 b4~ |
    b8.*8/9 e,16*4/3 fs8.*8/9 g16*4/3 a8.*8/9 g16*4/3 |
    \set Staff.timeSignatureFraction = 18/16
    \scaleDurations 2/3 {
      fs16 g fs cs d e  s4. fs8 s4 |
      g8 s4 s4. b8 s4 |
      c8 s4 s2. |
    }
    s2. * 2 |
  }
}

rightHand = {
  \global
  \set Staff.timeSignatureFraction = 18/16
  \trebleToBass
  <<
    \new Voice \rightHandUpper
    \new Voice \rightHandLower
  >>
}

leftHandUpper = \relative {
  \repeat volta 2 {
    \voiceThree b'4 b r8 b |
    a4 a r8 d |
    d4 cs\prall r8 g |
    g8.*8/9 e16*4/3 \appoggiatura { e8 } fs4 r8 a |
    d,8.*8/9 e16*4/3 f4 r8 \clef bass g |
    g8.*8/9 e16*4/3 \appoggiatura { d8 } c4 r8 e |
    a,8.*8/9 b16*4/3 c4 r8 d |
    d8.*8/9 b16*4/3 g4 r |
    
    \barNumberCheck 9
    s2. * 8 |
  }
  \repeat volta 2 {
    \barNumberCheck 17
    \clef treble fs'8.*8/9 e16*4/3 \appoggiatura { e8 } fs4 r8 d |
    g8.*8/9 a16*4/3 \appoggiatura { a8 } b4 r8 g' |
    e8.*8/9 b'16*4/3 \appoggiatura { b8 } a4 r8 a | 
    a8.*8/9 fs16*4/3 \appoggiatura { e8 } ds4 r8 fs |
    g8.*8/9 fs16*4/3 \appoggiatura { fs8 } e4 r8 g |
    g4 f r8 a |
    a8.*8/9 fs16*4/3 \appoggiatura { e8 } ds4 r8 fs |
    fs8.*8/9 ds16*4/3 e4\mordent s4 |
    
    \barNumberCheck 25
    s2. * 8 |
  }
}

leftHandLower = \relative {
  \repeat volta 2 {
    \voiceTwo g'4 d r8 g |
    g8.*8/9 e16*4/3 \appoggiatura { e8 } fs4 r8 a |
    b8.*8/9 g16*4/3 e4 r8 a, |
    d4 d r8 c! |
    b8.*8/9 c16*4/3 d4 r8 \clef bass g, |
    c4 e, r8 g |
    fs8.*8/9 g16*4/3 a4 r8 d, |
    g4 g, r |
    
    \barNumberCheck 9
    \set Staff.timeSignatureFraction = 18/16
    \scaleDurations 2/3 {
      \oneVoice g16 a g d e fs  g fs g a g a  b a b c b cs |
      d16 e d a b cs  d cs d e d e fs e fs g e fs |
      g16 a g b, e fs  g fs g a g a  b a b cs a b |
      cs16 d cs e, a b  cs b cs d cs d  \clef treble e d e fs d e |
      fs16 e fs a g a  d, cs d fs a b  c! b c a fs a |
      g16 fs g b a b  e, ds e g b cs  d! cs d b g b |
      cs16 b cs e d e  a, gs a cs e fs  g! fs g e cs e |
      fs16 e fs a g a  d, cs d fs a cs  d4.\mordent |
    }
  }
  \repeat volta 2 {
    \barNumberCheck 17
    \unset Staff.timeSignatureFraction
    \time 3/4
    \voiceTwo d,,4 c r8 c |
    b8.*8/9 d16*4/3 g4 r8 d' |
    cs4 ds4 r8 e |
    ds4 fs, r8 ds' |
    e4 b r8 b |
    a8.*8/9 b16*4/3 \appoggiatura { b8 } c4 r8 c |
    b4 a r8 a |
    a8.*8/9 fs16*4/3 g4 \clef bass \tupletOff \tuplet 3/2 { r16 e, fs g a b } |
    
    \barNumberCheck 25
    \set Staff.timeSignatureFraction = 18/16
    \scaleDurations 2/3 {
      \oneVoice c16 b c f e d  c d c b c b  a b a  g a fs! |
      b16 a b e d c  b c b a b a  g a g fs! g e |
      a16 g a d c b  a b a g a g  fs g fs e fs e |
      d16 cs d g fs e  d e d c d c  b c b a b a |
      g16 fs g c b a  g a g f g f  e f e d e d |
      c8. g'16 a b  c b c d c d  e d c b a g |
      fs16 e fs d e fs  g fs g a b c  d cs d e fs d |
      g8 r r  r16 a g fs g d  g,4. | \fermataUnderBarline
    }
  }
}

leftHand = {
  \global
  \clef bass
  \bassToTreble
  <<
    \new Voice \leftHandUpper
    \new Voice \leftHandLower
  >>
}

forceBreaks = {
  % page 1
  s2. * 2 \break
  s2. * 3 \break
  s2. * 3 \break
  s2. * 3 \break
  s2. * 2 \break
  s2. * 3 \pageBreak
  
  % page 2
  s2. * 3 \break
  s2. * 3 \break
  s2. * 2 \break
  s2. * 2 \break
  \grace{ s8 } s2. * 3 \break
}

varTwentySixNotes =
\score {
  \header {
    piece = \markup \large \bold "VARIATIO 26 a 2 Clav."
  }
  \keepWithTag layout  
  \new PianoStaff <<
    \new Staff = "upper" \rightHand
    \new Staff = "lower" \leftHand
    \new Devnull \forceBreaks
  >>
}

\include "articulate.ly"

varTwentySixMidi =
\book {
  \bookOutputName "variation-26-bwv-988"
  \score {
    \keepWithTag midi
    \articulate <<
      \new Staff = "upper" << \rightHand >>
      \new Staff = "lower" << \leftHand >>
    >>
    \midi {
      \tempo 4 = 92
    }
  }
}
