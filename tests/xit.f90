!> author: Jan Machacek, jan-machacek@outlook.com
!>* 20.12.2026, J. Machacek - Supply the Abaqus termination hook only for the standalone test executable
subroutine xit()
  implicit none
  error stop 'UMAT called XIT. See unit 7 for the input diagnostic.'
end subroutine xit
