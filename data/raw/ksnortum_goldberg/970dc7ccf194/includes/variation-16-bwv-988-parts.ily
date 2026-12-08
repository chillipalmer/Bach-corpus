%...+....1....+....2....+....3....+....4....+....5....+....6....+....7....+....

\version "2.24.0"
\language "english"

\include "global-variables.ily"

%%% Positions and shapes %%%

moveDownPrallA = \tweak X-offset 1 \etc

%%% Music %%%

global = {
  \time 2/2
  \key g \major
}

rightHand = \relative {
  \global
  \set Score.tempoHideNote = ##t
  \tempo 4 = 66
  \repeat volta 2 {
    r4 r32 g' a b c d e fs  g8. d16 b8. g16 |
    d'4.\mordent e8 c4~\downprall c8~ c32 b c d |
    g,8. g'32 fs  g8. e16 \grace { d8 } cs8. b'16 a8. g16 |
    \voiceOne fs4.\downprall \oneVoice g8 \grace { g } a2~ |
    a8~ a32 a g fs  g8. d16 \grace { e8 } \voiceOne f4.\mordent g8 |
    \grace { f8 } e8~ e32 d c b  \oneVoice c8~ c32 b a g  a8. a16 g'8.[\mordent
      g16] |
    << { \voiceOne g4~\arpeggio } \new Voice { \voiceThree d\arpeggio } >>
      \oneVoice g32 b a g fs e d c  a'8. c,16 a'8.[ c,16] |
    b4~\downprall b8~ b32 a g fs  g16-. d'-. e-. fs-.  g-.[ fs-. g-. a-.] |
    
    \barNumberCheck 9
    b8~ b32 a g fs  g8~ g32 fs e ds  \voiceOne e8. b16 cs8.\mordent d16 |
    \grace { d8 } cs8~ cs32 e fs g  a8. a16  a4~ a8~ a32 a g fs |
    g8~ g32 fs e ds  e8. b'16  d,4.\downprall cs16 b |
    cs8~ cs32 d cs d  d8.\prallprall cs32 d  e4~ e32 d cs b a g fs e |
    d8. fs16 a8.\mordent b16  << { c!4~ } \new Voice { \voiceThree a } >>
      c8~ c32 c b a |
    \oneVoice b8~ b32 cs d e  d8~\prallprall d32 cs d e  a,8~ a32 e' fs g  a8.
      cs,16 |
    \after 4 s8\turn d4. e8 \voiceOne e4.\downprall \oneVoice d8 |
    \alternative {
      { <fs, a d>1 | }
      { 
        \tempo 4. = 60
        \time 3/8 
        \barNumberCheck 17
        d'8 a'16 g fs e |
      }
    }
  }
  \repeat volta 2 {
    fs8\turn g a |
    d,16 fs e g fs a |
    g8 fs g |
    \voiceOne e8 ds e |
    a4.~ |
    a8 g16 e fs ds |
    b'4.~ |
    
    \barNumberCheck 25
    << { b16 c b a g fs } \new Voice { \voiceFour e8 r r } >> |
    \oneVoice g16 e a e b' e, |
    c'16 b a g fs e |
    \voiceOne d16 fs e g fs a |
    g16 a a8.\prallprall g32 a |
    b4 g8 |
    e8 fs ds |
    e4 r8 |
    
    \barNumberCheck 33
    r8 e16 d c b |
    c8 d e |
    a,16 c! b d cs e |
    d32[ e fs16]  fs8.\downprall e32 fs |
    \oneVoice g8 fs16 e d c |
    b16 d c e d f |
    << { \voiceOne e4.~ } \new Voice { \voiceFour r8 fs,! g\turn } >> |
    e'16 d c b c fs |
    
    \barNumberCheck 41
    \oneVoice a16 d, c b c a |
    b16 e d c d gs |
    b16 e, d c d b |
    \voiceOne c4.~ |
    c16 b a b c a |
    d4 b8 |
    g8 a fs |
    \alternative {
      {
        g4 \oneVoice r8 |
        r8 a'16 g fs e |
      }
      {
        \time 2/2
        <b, d g>1 
        \bar "|."
        \fermataOverBarline
      }
    }
  }
}

leftHandUpper = \relative {
  \repeat volta 2 {
    << { \voiceOne g4 } \\ { \voiceThree d } \\ { \voiceFive b } >> r r r8 r16
      \voiceThree b' |
    a4 s2. |
    s1 |
    \voiceUp d'4 s2. |
    s4 s8. \hideNoteHead d16~ d2 |
    c8 s4. s2 |
    b4\arpeggio s2. |
    s1 |
    
    \barNumberCheck 9
    s2. s8. b16 |
    a4 r8 r16 a'  ds,8. fs16 b,4~ |
    b4 r b2 |
    a4 b cs s |
    s2 fs,4 s |
    s4 \voiceDown r8 r16 b,  cs4 s |
    s2 \voiceUp cs' |
    \alternative {
      { s1 | }
      { 
        \time 3/8 
        \barNumberCheck 17
        s4. | 
      }
    }
  }
  \repeat volta 2 {
    s4. * 3 |
    c4.~ |
    c16 g' fs e ds e |
    b4.~ |
    b16 cs ds e fs ds |
    
    \barNumberCheck 25
    \voiceDown r8 e, ds |
    e4.~ |
    e4 r8 |
    \voiceUp a8 b c |
    d8 e fs |
    g4 d8 |
    g,8 a fs |
    g8 gs8.\prallprall fs32 gs |
    
    \barNumberCheck 33
    a4 gs8 |
    a8 g!4 |
    fs8 g e |
    fs16 r r8 r |
    \voiceDown r g, fs |
    g4.~ |
    g8 r r |
    \voiceUp a'8 r r |
    
    \barNumberCheck 41
    s4. * 3 |
    r16 g fs g a fs |
    d4.~ |
    d16 fs e g fs8 |
    b,8 c a |
    \alternative {
      {
        b4 s8 |
        s4. |
      }
      {
        \time 2/2
        s1 |
      }
    }
  }
}

leftHandLower = \relative {
  \repeat volta 2 {
    \voiceTwo g,4 s2 s8. g'16 |
    fs4~ \oneVoice fs32 d e fs g a b c  d8. a16 fs8. d16 |
    e4. g8 e4~\downprall e8~ e32 d e fs |
    d8. c'!32 b  c8. a16  fs8. e'16 d8. c16 |
    b4.-\moveDownPrallA \downprall b8 b~ b32 c b a  b8. g16 |
    c4~\mordent c8~ c32 d c b  c8~ c32 b a g  a8~ a32 g fs! e |
    d2~ d16 c32 b a g fs e  d16 fs a d |
    g,16-. d'-. e-. fs-.  g-.[ fs-. g-. a-.]  b4~\prallprall b8~ b32 a g fs |
    
    \barNumberCheck 9
    g16-. b-. cs-. ds-.  e-.[ ds-. e-. fs-.]  g8. g,16 g'8. g16 |
    g4~ g8~ g32 g fs e  fs8~ fs32 b, cs ds  e8. e16 |
    e4~ e8~ e32 c! b a  gs8. b16 e,8. gs16 |
    a4~ a16 a,32 b cs d e fs  g8. e16 cs8. a16 |
    fs'4~ fs8~ fs32 g fs e  d8~ d32 c! b a  g8~ g32 d' e fs |
    \stemDown g8.\mordent g,16  \voiceTwo g'8.[ g16]  g4~ \oneVoice g8~ g32 g
      fs e |
    fs16~ fs32 d e fs g a  b8. g16  a4 a, |
    \alternative {
      { d,4~ d16 d'32 e fs g a b  c!8. a16 fs8. d16 | }
      { 
        \time 3/8 
        \barNumberCheck 17
        d,4 r8 | 
      }
    }
  }
  \repeat volta 2 {
    \clef treble r8 d'''16 c! b a |
    b8 c d |
    g,16 b a c b d |
    r8 a16 g fs e |
    fs8 g a |
    ds,16 fs e g fs a |
    << { g8 \clef bass fs r } \\ { r8 \clef bass b,16 a g fs } >> |
    
    \barNumberCheck 25
    \voiceTwo g8 a b |
    e,16 g fs a g b |
    a8 b c |
    \oneVoice fs,16 a g b a c |
    b8 c d |
    g,16 b a c b d |
    c8 a b |
    e, e'16[ d c b] |
    
    \barNumberCheck 33
    c8 d e |
    a,16 c b d cs e |
    d4.~ |
    << { d8 \voiceThree r r } \new Voice { \voiceTwo r8 d,16 c b a } >> |
    \voiceTwo b8 c d |
    g,16 b a c b d |
    c16 b a g fs e |
    \oneVoice fs8 g\turn a |
    
    \barNumberCheck 41
    d,16 fs e g fs a |
    g8 a\turn b |
    e,16 gs fs a gs b |
    a16 e' a g fs e |
    fs16 g fs e d c |
    b16 d c e d fs |
    e8 c d |
    \alternative {
      {
        g,16 fs g a b c |
        d8 d, r |
      }
      {
        \time 2/2
        g1 | \fermataUnderBarline
      }
    }
  }
}

leftHand = {
  \global
  \clef bass
  \mergeDifferentlyDottedOn
  <<
    \new Voice \leftHandUpper
    \new Voice \leftHandLower
  >>
}

forceBreaks = {
  % page 1
  s1 * 3 \break
  s1 * 3 \break
  s1 * 2 \break
  s1 * 2 \break
  s1 * 3 \break
  s1 * 3 \pageBreak
  
  % page 2
  \time 3/8
  s4. * 7 \break
  s4. * 7 \break
  s4. * 7 \break
  s4. * 6 \break
}

varSixteenNotes =
\score {
  \header {
    piece = \markup \large \bold \column {
      "VARIATIO 16 a 1 Clav."
      "Ouverture"
    }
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

varSixteenMidi =
\book {
  \bookOutputName "variation-16-bwv-988"
  \score {
    \keepWithTag midi
    \articulate <<
      \new Staff = "upper" << \rightHand >>
      \new Staff = "lower" << \leftHand >>
    >>
    \midi {
      % tempi in right hand
    }
  }
}
