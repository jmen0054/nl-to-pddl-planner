; ERROR: Block a is in more than one place at once: b, the table.
; ERROR: Block c is in more than one place at once: a, the table.
; ERROR: Block b is marked clear, but a is on top of it.
; ERROR: Block a is marked clear, but c is on top of it.
(define (problem build-tower)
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
    (on C A)
    (on A B))
  (:goal
    (and (on A B)
         (on B C))))
