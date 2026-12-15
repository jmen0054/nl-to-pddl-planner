; ERROR: The PDDL could not be parsed: Expected 'define', found ':'  (at char 1), (line:1, col:2)
(:problem problem1
  (:domain blocksworld)
  (:objects
    A - block
    B - block
    C - block
  )
  (:init
    (ontable A)
    (ontable B)
    (ontable C)
    (clear A)
    (clear B)
    (clear C)
    (handempty)
    (on A B)
    (on B C)
  )
  (:goal
    (and
      (on C A)
      (on B C)
      (ontable A)
      (ontable B)
      (ontable C)
      (clear A)
      (clear B)
      (clear C)
      (handempty)
    )
  )
)
