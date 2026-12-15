; ERROR: Block a is marked clear, but b is on top of it.
; ERROR: Block c is marked clear, but d is on top of it.
(define (problem blocksworld-problem)
  (:domain blocksworld)
  (:objects
    A - block
    B - block
    C - block
    D - block)
  (:init
    (ontable A)
    (ontable C)
    (clear A)
    (clear C)
    (handempty)
    (on B A)
    (on D C))
  (:goal
    (on A C)))
