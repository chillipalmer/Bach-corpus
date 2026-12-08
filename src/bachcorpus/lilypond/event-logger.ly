%% Event logger for the Bach corpus pipeline (LilyPond >= 2.20).
%% Writes one tab-separated line per note/rest with exact rational time, spelled pitch and the
%% Voice / Staff context that produced it. Included via  -dinclude-settings=event-logger.ly
%% The output path is taken from the environment variable BACHCORPUS_EVENTS.

%% Compatibility: page-header predicates used by older Mutopia files were removed from LilyPond 2.24.
%% They only affect page headers, never the music, so they are defined as always-true when missing.
#(for-each (lambda (name)
   (if (not (defined? name))
       (module-define! (current-module) name (lambda (layout props) #t))))
  '(print-page-number-check-first not-first-page not-part-first-page part-first-page first-page
    not-single-page last-page))

#(define bc-port #f)
#(define bc-score-no 0)
#(define (bc-out) (if (not bc-port)
   (set! bc-port (open-file (or (getenv "BACHCORPUS_EVENTS") "events.tsv") "w"))) bc-port)
#(define (bc-mom m) (format #f "~a/~a" (ly:moment-main-numerator m) (ly:moment-main-denominator m)))
#(define (bc-grace m) (format #f "~a/~a" (ly:moment-grace-numerator m) (ly:moment-grace-denominator m)))
#(define (bc-ctxid c) (let ((i (ly:context-id c))) (if (and (string? i) (not (string-null? i))) i "")))
#(define (bc-art-names ev)
   (let loop ((as (ly:event-property ev 'articulations)) (acc '()))
     (if (null? as) (string-join (reverse acc) ",")
       (let* ((a (car as)) (nm (ly:music-property a 'name))
              (ty (ly:music-property a 'articulation-type)))
         (loop (cdr as)
           (cons (cond ((symbol? ty) (symbol->string ty)) ((string? ty) ty)
                       ((symbol? nm) (symbol->string nm)) (else "?")) acc))))))
#(define (bc-art-type ev)
   (let ((ty (ly:event-property ev 'articulation-type)))
     (cond ((symbol? ty) (symbol->string ty)) ((string? ty) ty) (else "?"))))

#(define (bc-log engraver ev kind)
   (let* ((ctx (ly:translator-context engraver))
          (staff (ly:context-find ctx 'Staff))
          (now (ly:context-current-moment ctx))
          (mpos (ly:context-property ctx 'measurePosition))
          (bar (ly:context-property ctx 'currentBarNumber))
          (dur (ly:event-property ev 'duration))
          (tr (ly:context-property ctx 'instrumentTransposition))
          (p0 (ly:event-property ev 'pitch))
          ;; transposing instruments (\transposition): log sounding (concert) pitch
          (p (if (and (ly:pitch? p0) (ly:pitch? tr)) (ly:pitch-transpose p0 tr) p0))
          (origin (ly:event-property ev 'origin))
          (loc (if (ly:input-location? origin) (ly:input-file-line-char-column origin) '("?" 0 0 0))))
     (display (string-join (list
        (number->string bc-score-no) kind (bc-mom now) (bc-grace now)
        (if (ly:moment? mpos) (bc-mom mpos) "")
        (if (number? bar) (number->string bar) "")
        (if (ly:duration? dur) (bc-mom (ly:duration-length dur)) "")
        (if (ly:pitch? p) (number->string (ly:pitch-notename p)) "")
        (if (ly:pitch? p) (format #f "~a" (ly:pitch-alteration p)) "")
        (if (ly:pitch? p) (number->string (+ 4 (ly:pitch-octave p))) "")
        (bc-ctxid ctx) (number->string (object-address ctx))
        (if (ly:context? staff) (bc-ctxid staff) "")
        (if (ly:context? staff) (number->string (object-address staff)) "")
        (if (ly:context? staff) (let ((n (ly:context-property staff 'instrumentName))) (if (string? n) n "")) "")
        (cond ((string=? kind "art") (bc-art-type ev))
              ((string=? kind "tie") "TieEvent")
              (else (bc-art-names ev)))
        (format #f "~a:~a:~a" (car loc) (cadr loc) (caddr loc))
        (if (and (ly:pitch? tr) (not (= 0 (ly:pitch-semitones tr)))) (number->string (ly:pitch-semitones tr)) ""))
        "\t") (bc-out))
     (newline (bc-out))))

#(define (bc-logger context)
   (make-engraver
     (listeners
       ((note-event engraver event) (bc-log engraver event "note"))
       ((rest-event engraver event) (bc-log engraver event "rest"))
       ;; post-events of single notes are broadcast separately (inside chords they stay attached)
       ((articulation-event engraver event) (bc-log engraver event "art"))
       ((tie-event engraver event) (bc-log engraver event "tie")))))

#(define (bc-score-counter context)
   (make-engraver ((initialize engraver) (set! bc-score-no (1+ bc-score-no)))))

\layout {
  \context { \Voice \consists #bc-logger }
  \context { \Score \consists #bc-score-counter }
}
