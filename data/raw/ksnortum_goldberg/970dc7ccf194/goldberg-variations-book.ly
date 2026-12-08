%...+....1....+....2....+....3....+....4....+....5....+....6....+....7....+....

\version "2.24.0"

\include "includes/header-paper.ily"
\include "includes/title-page.ily"
\include "includes/aria-bwv-988-parts.ily"
\include "includes/variation-01-bwv-988-parts.ily"
\include "includes/variation-02-bwv-988-parts.ily"
\include "includes/variation-03-bwv-988-parts.ily"
\include "includes/variation-04-bwv-988-parts.ily"
\include "includes/variation-05-bwv-988-parts.ily"
\include "includes/variation-06-bwv-988-parts.ily"
\include "includes/variation-07-bwv-988-parts.ily"
\include "includes/variation-08-bwv-988-parts.ily"
\include "includes/variation-09-bwv-988-parts.ily"
\include "includes/variation-10-bwv-988-parts.ily"
\include "includes/variation-11-bwv-988-parts.ily"
\include "includes/variation-12-bwv-988-parts.ily"
\include "includes/variation-13-bwv-988-parts.ily"
\include "includes/variation-14-bwv-988-parts.ily"
\include "includes/variation-15-bwv-988-parts.ily"
\include "includes/variation-16-bwv-988-parts.ily"
\include "includes/variation-17-bwv-988-parts.ily"
\include "includes/variation-18-bwv-988-parts.ily"
\include "includes/variation-19-bwv-988-parts.ily"
\include "includes/variation-20-bwv-988-parts.ily"
\include "includes/variation-21-bwv-988-parts.ily"
\include "includes/variation-22-bwv-988-parts.ily"
\include "includes/variation-23-bwv-988-parts.ily"
\include "includes/variation-24-bwv-988-parts.ily"
\include "includes/variation-25-bwv-988-parts.ily"
\include "includes/variation-26-bwv-988-parts.ily"
\include "includes/variation-27-bwv-988-parts.ily"
\include "includes/variation-28-bwv-988-parts.ily"
\include "includes/variation-29-bwv-988-parts.ily"
\include "includes/variation-30-bwv-988-parts.ily"
\include "includes/aria-da-capo-bwv-988-parts.ily"

% Title page

\titlePage

% Table of contents

\bookpart {
  \header {
    title = ##f
    subtitle = ##f
    composer = ##f
    arranger = ##f
    copyright = ##f
    tagline = ##f
  }
  \markuplist \table-of-contents
}

% PDF

\tocItem \markup "Aria"
\ariaNotes
\pageBreak
\tocItem \markup "VARIATIO 1 a 1 Clav."
\varOneNotes
\pageBreak
\tocItem \markup "VARIATIO 2 a 1 Clav."
\varTwoNotes
\tocItem \markup "VARIATIO 3 a 1 Clav. Canone all' Unisuono"
\varThreeNotes
\pageBreak
\tocItem \markup "VARIATIO 4 a 1 Clav."
\varFourNotes
\pageBreak
\tocItem \markup "VARIATIO 5 a 1 ovvero 2 Clav."
\varFiveNotes
\pageBreak
\tocItem \markup "VARIATIO 6 a 1 Clav. Canone alla Seconda"
\varSixNotes
\pageBreak
\tocItem \markup "VARIATIO 7 a 1 ovvero 2 Clav."
\varSevenNotes
\pageBreak
\tocItem \markup "VARIATIO 8 a 2 Clav."
\varEightNotes
\pageBreak
\tocItem \markup "VARIATIO 9 a 1 Clav. Canone alla Terza"
\varNineNotes
\pageBreak
\tocItem \markup "VARIATIO 10 a 1 Clav. Fughetta"
\varTenNotes
\pageBreak
\tocItem \markup "VARIATIO 11 a 2 Clav."
\varElevenNotes
\pageBreak
\tocItem \markup "VARIATIO 12 Canone alla Quarta"
\varTwelveNotes
\pageBreak
\tocItem \markup "VARIATIO 13 a 2 Clav."
\varThirteenNotes
\pageBreak
\tocItem \markup "VARIATIO 14 a 2 Clav."
\varFourteenNotes
\pageBreak
\tocItem \markup "VARIATIO 15 a 1 Clav. Canone alla Quinta"
\varFifteenNotes
\pageBreak
\tocItem \markup "VARIATIO 16 a 1 Clav. Ouverture"
\varSixteenNotes
\pageBreak
\tocItem \markup "VARIATIO 17 a 2 Clav."
\varSeventeenNotes
\pageBreak
\tocItem \markup "VARIATIO 18 a 1 Clav. Canone alla Sexta"
\varEighteenNotes
\pageBreak
\tocItem \markup "VARIATIO 19 a 1 Clav."
\varNinteenNotes
\pageBreak
\tocItem \markup "VARIATIO 20 a 2 Clav."
\varTwentyNotes
\pageBreak
\tocItem \markup "VARIATIO 21 Canone alla Settima"
\varTwentyOneNotes
\pageBreak
\tocItem \markup "VARIATIO 22 a 1 Clav."
\varTwentyTwoNotes
\pageBreak
\tocItem \markup "VARIATIO 23 a 2 Clav."
\varTwentyThreeNotes
\pageBreak
\tocItem \markup "VARIATIO 24 a 1 Clav. Canone all' Ottava"
\varTwentyFourNotes
\pageBreak
\tocItem \markup "VARIATIO 25 a 2 Clav."
\varTwentyFiveNotes
\pageBreak
\tocItem \markup "VARIATIO 26 a 2 Clav."
\varTwentySixNotes
\pageBreak
\tocItem \markup "VARIATIO 27 a 2 Clav. Canone alla Nona"
\varTwentySevenNotes
\pageBreak
\tocItem \markup "VARIATIO 28 a 2 Clav."
\varTwentyEightNotes
\pageBreak
\tocItem \markup "VARIATIO 29 a 1 ovvero 2 Clav."
\varTwentyNineNotes
\pageBreak
\tocItem \markup "VARIATIO 30 a 1 Clav."
\varThirtyNotes
\pageBreak
\tocItem \markup "Aria da Capo è Fine"
\ariaDaCapoNotes

% Midi

\ariaMidi
\varOneMidi
\varTwoMidi
\varThreeMidi
\varFourMidi
\varFiveMidi
\varSixMidi
\varSevenMidi
\varEightMidi
\varNineMidi
\varTenMidi
\varElevenMidi
\varTwelveMidi
\varThirteenMidi
\varFourteenMidi
\varFifteenMidi
\varSixteenMidi
\varSeventeenMidi
\varEighteenMidi
\varNinteenMidi
\varTwentyMidi
\varTwentyOneMidi
\varTwentyTwoMidi
\varTwentyThreeMidi
\varTwentyFourMidi
\varTwentyFiveMidi
\varTwentySixMidi
\varTwentySevenMidi
\varTwentyEightMidi
\varTwentyNineMidi
\varThirtyMidi
\ariaDaCapoMidi
