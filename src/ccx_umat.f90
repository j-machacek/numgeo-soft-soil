!> author: Jan Machacek, jan-machacek@outlook.com
!>* 20.12.2026, J. Machacek - Build the complete UMAT for CalculiX and standalone tests

module ngss_host
  use, intrinsic :: iso_fortran_env, only: error_unit
  implicit none
contains
  !> author: Jan Machacek, jan-machacek@outlook.com
  !>* 20.12.2026, J. Machacek - Report permanent input errors to the host
  subroutine fatal(message,model,noel,npt)
    character(*), intent(in) :: message,model
    integer, intent(in) :: noel,npt
    write(error_unit,'(3a,i0,a,i0,2a)') 'numgeo UMAT [',trim(model),'] element ',noel,', point ',npt,': ',trim(message)
    error stop 1
  end subroutine fatal
end module ngss_host

include 'tensors.f90'
include 'soft_soil.f90'
include 'umat.f90'
