; CHECK OK
(define (problem example-def)
  (:domain blocksworld)
  (:objects A B C - block)
  (:init
    (holding A)
    (ontable B)
    (ontable C)
    (clear A)
    (clear B)
    (clear C))
  (:goal
    (and (on A C)
         (on C B))))
