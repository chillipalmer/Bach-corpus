%...+....1....+....2....+....3....+....4....+....5....+....6....+....7....+....

% NOTE: changes made here should be made in aria-de-capo-bwv-988-parts.ily too

\version "2.24.0"
\language "english"

\include "global-variables.ily"

global = {
  \time 3/4
  \key g \major
}

rightHandUpper = \relative {
  \repeat volta 2 {
    g''4 g( a8.)\mordent b16 |
    a8 \grace { g16 } fs8 \grace { e16 } d2 |
    g,4\mordent g4.\downprall fs16 g |
    a32( g fs16) g32( fs e16) \grace { e8 } d2 |
    d'4 d( e8.)\mordent f16 |
    e8 \appoggiatura { d16 } c8 \appoggiatura { b16 } a4. fs'!8\turn |
    g32( fs16.) a32( g16.)  fs32( e16.) d32( c16.) \appoggiatura { \slurUp c8 }
      \slurNeutral a'8. c,16 |
    b32( g16.) fs8 \appoggiatura { fs } g2\mordent |
    
    \barNumberCheck 9
    b4 b( cs8.)\mordent d16 |
    \voiceOne d16 cs b a d2 |
    << 
      { g4\arpeggio } 
      \\ 
      { \voiceThree e\arpeggio } 
      \\ 
      { \voiceFive b\arpeggio } 
    >> \oneVoice g'4.\downprall fs16 g |
    g8 \grace { fs16 } e8 cs4.\lineprall e8 |
    a16( g fs e) d8 a4~ \stemUp a32 b c16 |
    \stemNeutral b16( a g fs) e8  \grace { d'16 } cs4~ cs32 d e16 |
    \voiceOne d16( cs b a) g'8 b,4 cs8 |
    \grace { cs16 } d8~ d32 e d cs! \grace { cs8 } d2 |
  }
  \repeat volta 2 {
    \barNumberCheck 17
    \oneVoice a4\mordent a4~\downprall a16 a32( b c d e16) |
    \appoggiatura { e16 } d8 \appoggiatura { c16 } b8 \grace { a8 } g4.
      g'8 |
    \grace { fs16 } e8. fs32 ds \appoggiatura { ds8 } e4.\mordent
      a32 b a g |
    a8. fs16 \appoggiatura { \slurUp e8 } \slurNeutral ds4. b8 |
    \schleiferGrace { e8 } g8. fs16 \grace { fs8 } e4~ e16 b c32( b a b) |
    g'32( e16.) fs32( ds16.) \grace { ds8 } e4~ e16 g, fs e |
    \voiceOne fs8. e'16 \grace { e } ds8 \schleiferGrace { fs } a g fs |
    \grace { fs16 } e8. fs32 ds \grace { ds8 } e2 |
    
    \barNumberCheck 25
    \oneVoice e8 \appoggiatura { d16 } c8 \appoggiatura { b16 } a4. b16 c |
    d32( c b16) c32( b a16) \grace { a8*1/2 } g4. a16 b |
    \voiceOne c16 d c b  c a e a  c4~ |
    c16 d c b  c a fs a  c e d c |
    b16 c b a  b g d g  b g c d |
    e16 f e d  e c g c  e c fs g |
    a16 c, b a  b c d g,  b a g fs |
    g4~ g16 d g fs \appoggiatura { \slurDown fs8 } g4 | \fermataOverBarline
  }
}

rightHandLower = \relative {
  \voiceFour 
  \repeat volta 2 {
    s2. * 8 |
    
    \barNumberCheck 9
    s2. |
    s8. \hideNoteHead a'16~ a2 |
    g4\arpeggio s2 |
    s2. * 3 |
    fs4 e8. fs16 g4~ |
    g4 fs2 |
  }
  \repeat volta 2 {
    \barNumberCheck 17
    s2. * 6 |
    fs4. c'8 b a~ |
    a4 g2 |
    
    \barNumberCheck 25
    s2. * 2 |
    s4. e8~ e16 b' a g |
    fs4 r8 fs4. |
    g8 r r d8. g~ |
    g4 r8 g8. c |
    s2. |
    r16 c, b a b2 |
  }
}

rightHand = {
  \global
  \mergeDifferentlyDottedOn
  <<
    \new Voice \rightHandUpper
    \new Voice \rightHandLower
  >>
}

leftHandUpper = \relative {
  \voiceThree 
  \repeat volta 2 {
    r4 << { b2 } \new Voice { \voiceFive g'4\rest d } >> |
    r4 << { a2 } \new Voice { \voiceFive f'4\rest d } >> |
    r4 << { g,2 } \new Voice { \voiceFive e'4\rest cs } >> |
    r4 << { fs,2 } \new Voice { \voiceFive d'4\rest a } >> |
    r4 << { d,2 } \new Voice { \voiceFive c'4\rest g } >> |
    r4 << { e4. } \new Voice { \voiceFive c'4\rest a } >> |
    r8 c8~ c8 b16 a  g fs e fs |
    g8 a b2 |
    
    \barNumberCheck 9
    r4 << { b2 } \new Voice { \voiceFive g'4\rest e } >> |
    a,4 s2 |
    r8 b e4. d8 |
    cs8 d e2 |
    r4 << { a,2 } \new Voice { \voiceFive f'4\rest d } >> |
    r4 b e |
    s2. |
    r4 r8 a, d4 |
  }
  \repeat volta 2 {
    \barNumberCheck 17
    r8 e fs2\mordent |
    r8 c d2 |
    r8 e g4 fs8\prall e |
    ds8 e fs2 |
    r8 a, g\prallprall fs g4 |
    r8 a g\prallprall fs g b |
    r4 r r8 ds, |
    e4 s2 |
    
    \barNumberCheck 25
    r4 << { \voiceFive c'4\rest a~ } \new Voice { \voiceThree e2 } >> |
    \voiceThree a8 fs \grace { e16 } d8 e16 fs  g fs g8~ |
    g8[ e] a r r4 |
    s2. * 5 |
  }
}

leftHandLower = \relative {
  \voiceTwo 
  \repeat volta 2 {
    g2. |
    fs2. |
    e2. |
    d2~ d8 c! |
    b2. |
    c2~ c8 d |
    e8 c d2 |
    g,4. d'8 e8.\mordent fs16 |
    
    \barNumberCheck 9
    g2.~ |
    g4 fs8^\prallprall e fs b |
    e,4. e8 fs g |
    a4. b8 a g |
    fs2. |
    g2. |
    a2. |
    d,2. |
  }
  \repeat volta 2 {
    \barNumberCheck 17
    d'2 c4 |
    b4. a8 b4 |
    c4. b8 a4 |
    b4. a8 g fs |
    e2 d4 |
    c2 b4 |
    a8 c b a b4 |
    e8 b e, b' e d! |
    
    \barNumberCheck 25
    c2. |
    b2. |
    a4. g8 fs e |
    \oneVoice d8 a' d c b a |
    g8 d' g f e d |
    c8 g' c b a g |
    fs8 d g[ b] d d, |
    g4. d8 g,4 | \fermataUnderBarline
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
  s2. * 4 \break
  s2. * 3 \break
  s2. * 3 \break
  s2. * 3 \break
  s2. * 3 \pageBreak
  
  % page 2
  s2. * 3 \break
  s2. * 3 \break
  s2. * 4 \break
  s2. * 3 \break
}

ariaNotes =
\score {
  \header {
    title = "Aria"
    subtitle = "mit verschiedenen Veränderungen für Cembalo mit 2 Manualen"
  }
  \keepWithTag layout  
  \new PianoStaff <<
    \new Staff = "upper" \rightHand
    \new Staff = "lower" \leftHand
    \new Devnull \forceBreaks
  >>
}

\include "articulate.ly"

ariaMidi =
\book {
  \bookOutputName "aria-bwv-988"
  \score {
    \keepWithTag midi
    \articulate <<
      \new Staff = "upper" << \rightHand >>
      \new Staff = "lower" << \leftHand >>
    >>
    \midi {
      \tempo 4 = 42
    }
  }
}
