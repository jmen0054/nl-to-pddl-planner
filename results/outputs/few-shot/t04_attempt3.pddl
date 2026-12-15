; ERROR: Block b is not anywhere (not on the table, a block, or in the hand).
; ERROR: Block b is marked clear, but a is on top of it.
(define (problem example-def)
  (:domain blocksworld)
  (:objects A B C - block)
  (:init
    (on A B)
    (ontable C)
    (clear A)
    (clear B)
    (handempty))
  (:goal
    (and (on C B)
         (on B A))))
