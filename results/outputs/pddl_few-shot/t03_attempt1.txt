; ERROR: Block a is marked clear, but c is on top of it.
(define (problem example-def)
  (:domain blocksworld)
  (:objects A B C - block)
  (:init
    (on C A)
    (ontable A)
    (ontable B)
    (clear C)
    (clear A)
    (clear B)
    (handempty))
  (:goal
    (and (on A B)
         (on B C))))
