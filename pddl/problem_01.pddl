(define (problem tower-abc)
  (:domain blocksworld)

  (:objects A B C - block)

  (:init
    (on C A)
    (ontable A)
    (ontable B)
    (clear C)
    (clear B)
    (handempty)
  )

  (:goal
    (and (on A B)
         (on B C))
  )
)