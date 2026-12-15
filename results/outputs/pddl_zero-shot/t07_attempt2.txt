; ERROR: The PDDL could not be parsed: Expected 'define', found ':'  (at char 1), (line:1, col:2)
(:problem blocksworld-problem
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
