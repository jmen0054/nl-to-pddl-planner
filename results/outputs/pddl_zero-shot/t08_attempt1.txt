; ERROR: The PDDL could not be parsed: Expected 'define', found ':'  (at char 1), (line:1, col:2)
(:problem blocksworld-problem
  (:domain blocksworld)
  (:objects
    A B C D E
  )
  (:init
    (ontable A)
    (ontable B)
    (ontable C)
    (ontable D)
    (ontable E)
    (clear A)
    (clear B)
    (clear C)
    (clear D)
    (clear E)
    (handempty)
  )
  (:goal
    (and (on A B)
         (on C E))
  )
)
