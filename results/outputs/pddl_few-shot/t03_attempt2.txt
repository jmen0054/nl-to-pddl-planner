; CHECK OK
(define (problem example-def)
  (:domain blocksworld)
  (:objects A B C - block)
  (:init
    (on C A)
    (ontable A)
    (ontable B)
    (clear B)
    (clear C)
    (handempty))
  (:goal
    (and (on A B)
         (on B C))))
