; ERROR: The PDDL could not be parsed: 'object'
(define (problem tower)
  (:domain blocksworld)
  (:objects A B C D E)
  (:init (ontable A) (ontable B) (ontable C) (ontable D) (ontable E)
         (handempty))
  (:goal (and (on A E) (on B A) (on C B) (on D C) (on E D))))
