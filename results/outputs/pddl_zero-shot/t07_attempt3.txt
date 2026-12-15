; ERROR: Block a is in more than one place at once: the table, the hand.
; ERROR: The hand is marked empty but is also holding a.
(define (problem blocksworld-problem)
  (:domain blocksworld)
  (:objects
    A - block
    B - block
    C - block)
  (:init
    (ontable A)
    (ontable B)
    (ontable C)
    (clear A)
    (clear B)
    (clear C)
    (handempty)
    (holding A))
  (:goal
    (and (on A C)
         (on C B))))
