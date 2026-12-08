%...+....1....+....2....+....3....+....4....+....5....+....6....+....7....+....

%% See notes on variation 26 for the reason for 16.*8/9 and 32*4/3 durations.

\version "2.24.0"
\language "english"

\include "global-variables.ily"

%%% Positions and shapes %%%

moveClefA = \once \override Staff.Clef.extra-spacing-width = #'(0 . -0.5)
moveClefB = \once \override Staff.Clef.extra-spacing-width = #'(0 . -0.5)
moveClefC = \once \override Staff.Clef.extra-spacing-width = #'(-1 . -0.5)
moveClefD = \once \override Staff.Clef.extra-spacing-width = #'(-0.5 . -0.5)
moveClefD = \once \override Staff.Clef.extra-spacing-width = #'(-0.5 . 0)
moveClefE = \once \override Staff.Clef.extra-spacing-width = #'(-0.5 . 0)

%%% Music %%%

global = {
  \time 3/4
  \key g \major
}

rightHandUpper = \relative {
  \repeat volta 2 {
    \voiceOne r8 r16 g' r g r g r g r g |
    r8 r16 d' r d r d r d r d |
    r8 r16 g r g r g r g r g |
    fs16 r r8 \oneVoice \tuplet 3/2 8 { r16 c' b  c, b' a } \tupletOff
      \tuplet 3/2 { b,16 a' g  a, g' fs } |
    \voiceOne g8 r16 g r g r g r g r f |
    r8 r16 e r e r e r e r e |
    r8 r16 d r d r d r d r c! |
    b16 r r8 \oneVoice \tupletOn \tuplet 3/2 8 { r16 a b  \stemUp c b a }
      \tupletOff \tuplet 3/2 { b a g  \stemNeutral e' d c } |
      
    \barNumberCheck 9
    \tuplet 3/2 { 
      d16 r g,  fs c r  r r g'  a fs r  r r b  cs a r |
      r16 r d  cs g r  r r d'  e cs r  r r fs  d b r |
      r16 r c!  b g r  r r a  g e r  r r fs  e cs r |
      r16 r fs  e cs r  r r \clef bass d  cs a r  r r b  a fs r |
      r16 r b  a fs r  r r g  fs d r  r r e  d b r |
      r16 r e  d b r  r r c  b g r  r r a  g e r |
      r16 g' a  e' a, g  r fs a  d a fs  r e g  cs g e |
    }
    \voiceOne r8 r16 d' r d r d r4 |
  }
  \repeat volta 2 {
    \barNumberCheck 17
    \tuplet 3/2 { 
      \clef treble \oneVoice r16 r b''  a fs r  r r g  fs d r  r r e  d b r |
      r16 r e  d b r  r r c  b g r  r r a  g e r |
      r16 r f  e c r  r r \clef bass d  c a r  r r b  a fs! r |
      r16 r g  fs ds r  r r e  ds b r  r r c!  b g r |
    }
    \clef treble \voiceOne r8 r16 e''' r e r e r e r e |
    r8 r16 e r e r e r e r e |
    \tuplet 3/2 { \oneVoice r fs g  a b c~  c b a  g fs e  ds c! b  a g fs } |
    \voiceOne e16 e' r e r c r c r g r g |
    
    \barNumberCheck 25
    \tuplet 3/2 { 
      \moveClefD \clef bass \oneVoice r16 e, f  fs g gs  r b c  d c b
        \clef treble c d e  fs g! a |
      \moveClefE \clef bass r16 d,, ef  e f fs  r a b  c b a  \clef treble
        b c d  e fs g |
      c,16 r fs  e c r  r r \clef bass d c a r  r r b  a fs r |
      \clef treble r16 r b'  a fs r  r r g  fs d r  r r e  d b r |
      r16 r e'  d b r  r r c  b g r  r r a  g e r |
      r16 r a'  g e r  r r f  e c r  r r d  c a r |
      r16 a b  c d e~  e d c  b a g~  g fs g  a b c |
    }
    \grace { c8 } b \voiceOne r16 g' r g r g r4 | \fermataOverBarline
  }
}

rightHandLower = \relative {
  \repeat volta 2 {
    \voiceFour r8 r16 <b d> r q r q r q r q |
    r8 r16 <fs' a> r q r q r q r q |
    r8 r16 <b e>16 r q r q r q r <cs e> |
    <a d>16 r r8 s2 |
    <b d>8 r16 q r q r q r q r q |
    r8 r16 <g c> r q r q r q r q |
    r8 r16 <fs! a> r q r q r q r q |
    <d g>16 r r8 s2 |
    
    \barNumberCheck 9
    s2. * 7 |
    r8 r16 <fs, a> r q r q r4 |
  }
  \repeat volta 2 {
    \barNumberCheck 17
    s2. * 4 |
    r8 r16 <g' b> r q r q r q r q |
    r8 r16 q r q r q r q r q |
    s2. |
    s16 q r q r <e g> r q r <b e> r q |
    
    \barNumberCheck 25
    s2. * 7 |
    s8 r16 <b' d> r q r q r4 |
  }
}

rightHand = {
  \global
  \beamEighthNotes.34
  <<
    \new Voice \rightHandUpper
    \new Voice \rightHandLower
  >>
}

leftHandUpper = \relative {
  \repeat volta 2 {
    s4 \voiceThree \clef treble fs'16 r fs r fs r fs r |
    s4 cs'16 r cs r cs r cs r |
    s4 fs16 r e r fs r e r |
    s2. |
    s4 fs16 r fs r fs r d r |
    s4 d16 r d r d r c r |
    s4 cs16 r cs r cs r a r |
    s2. |
    
    \barNumberCheck 9
    s2. * 7 |
    s4 cs,16 r cs r s4 |
  }
  \repeat volta 2 {
    \barNumberCheck 17
    s2. * 4 |
    s4 ds'16 r ds r g, r ds' r |
    s4 ds16 r ds r b r ds r |
    s2. |
    s8 ds16 r b r b r fs r fs r |
    
    \barNumberCheck 25
    s2. * 7 |
    s4 fs'16 r fs r s4 |
  }
}

leftHandLower = \relative {
  \repeat volta 2 {
    \oneVoice g8 g, \voiceTwo \clef treble <a' c>16 r q r q r q r |
    \oneVoice \clef bass fs8 fs, \voiceTwo \moveClefA \clef treble <e'' g>16 r
      q r q r q r |
    \oneVoice \clef bass e,8 e, \voiceTwo \clef treble <a'' d>16 r <g cs> r
      <a d> r <g cs> r |
    \oneVoice \clef bass r16 d a fs  d16.*8/9 d'32*4/3 e,16.*8/9[ c'32*4/3]
      d,16.*8/9 b'32*4/3 c,16.*8/9[ a'32*4/3] |
    b,8 b' \voiceTwo \clef treble <a' c>16 r q r q r <g b> r |
    \oneVoice \clef bass c,,8 c' \voiceTwo \clef treble <f b>16 r q r q r <e a>
      r |
    \oneVoice \clef bass d,8 d' \voiceTwo \clef treble <e g>16 r q r q r <d fs>
      r |
    \oneVoice \clef bass r16 g, d b  \stemDown g16.*8/9 g'32*4/3
      fs16.*8/9[ d'32*4/3] g,16.*8/9 e'32*4/3 a,16.*8/9[ fs'32*4/3] 
      \stemNeutral |
      
    \barNumberCheck 9
    \tupletOff
    \beamEighthNotes.34
    \tuplet 3/2 { 
      b,16 d r  r r a  b d r  r8 \clef treble c16  d g r  r r e |
      fs a r  r r e  fs a r  r r g  a d r  r r a |
      g16 b r  r r fs  e g r  r r d  cs e r  r r \clef bass b |
      a16 cs r  r r b  a cs r  r r g  fs a r  r r e |
      d16 fs r  r r e  d fs r  r r c  b d r  r r a |
      g16 b r  r r a  g b r  r r fs  e g r  r r d |
    }
    \beamQuarterNotes.34
    cs8 cs' d fs, g a |
    d,8 d' \voiceTwo <e g>16 r q r \oneVoice d,4 |
  }
  \repeat volta 2 {
    \barNumberCheck 17
    \beamEighthNotes.34
    \tuplet 3/2 { 
      \clef treble d'''16 fs r  r r e  d fs r  r r c!  b d r  r r a |
      g16 b r  r r a  g b r  r r fs  e g r  r r d |
      c16 e r  r r \clef bass b  a c r  r r g  fs! a r  r r e |
      ds16 fs r  r r cs  b ds r  r r a  g b r  r r fs |
    }
    \beamQuarterNotes.34
    e8 e' \moveClefB \clef treble \voiceTwo <fs' a>16 r q r g, r <fs' a> r |
    \clef bass \oneVoice c,8 c' \clef treble \voiceTwo <fs a>16 r q r b, r
      <fs' a> r |
    \clef bass \oneVoice a,8 ds, e a b b, |
    e8\noBeam \moveClefC \clef treble \voiceTwo <fs' a>16 r <ds fs>r q r
      <a ds> r q r |
    
    \barNumberCheck 25
    \clef bass \oneVoice c,8 b' a gs a c, |
    b8 a' g fs g b, |
    \beamEighthNotes.34
    \tuplet 3/2 { 
      a16 a' r  r r b  a c r  r r g  fs a r  r r e |
      d16 d' r  r r e  d fs r  r r c  b d r  r r a |
      g16 g' \clef treble r  r r a  g b r  r r f  e g r  r r d |
      c16 c' r  r r d  c e r  r r b  a c r  r r g |
    }
    \beamQuarterNotes.34
    fs!8 \clef bass a, b c d d, |
    g8 g, \clef treble \voiceTwo <a'' c>16 r q r \clef bass \oneVoice g,4 |
    \fermataUnderBarline
  }
}

leftHand = {
  \global
  \clef bass
  <<
    \new Voice \leftHandUpper
    \new Voice \leftHandLower
  >>
}

forceBreaks = {
  % page 1
  s2. * 3 \break
  s2. * 3 \break
  s2. * 3 \break
  s2. * 2 \break
  s2. * 2 \break
  s2. * 3 \pageBreak
  
  % page 2
  s2. * 2 \break
  s2. * 2 \break
  s2. * 3 \break
  s2. * 3 \break
  s2. * 3 \break
}

varTwentyNineNotes =
\score {
  \header {
    piece = \markup \large \bold "VARIATIO 29 a 1 ovvero 2 Clav."
  }
  \keepWithTag layout  
  \new PianoStaff <<
    \new Staff = "upper" \rightHand
    \new Staff = "lower" \leftHand
    \new Devnull \forceBreaks
  >>
  \layout {}
}

\include "articulate.ly"

varTwentyNineMidi =
\book {
  \bookOutputName "variation-29-bwv-988"
  \score {
    \keepWithTag midi
    \articulate <<
      \new Staff = "upper" << \rightHand >>
      \new Staff = "lower" << \leftHand >>
    >>
    \midi {
      \tempo 4 = 88
    }
  }
}
