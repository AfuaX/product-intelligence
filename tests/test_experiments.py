import numpy as np
from experiments import simulate,holm

def test_reproducible():
 assert all(np.array_equal(a,b) for a,b in zip(simulate('Successful'),simulate('Successful')))
def test_assignment_failure():
 assert .60<simulate('Assignment failure')[0].mean()<.70
def test_holm():
 assert np.allclose(holm([.01,.04,.03]),[.03,.06,.06])
