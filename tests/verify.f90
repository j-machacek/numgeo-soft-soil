!=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~
!                                          numgeo
!                Copyright (C) 2018-2026 Jan Machacek, Patrick Staubach
!=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~
!
! PROGRAM: verify
!
!> author: Jan Machacek, jan-machacek@outlook.com
!> date: 20.12.2026
!
! DESCRIPTION:
!> Verify the UMAT interface, initialisation, state updates and tangent at a material point.
!> Exercise the input checks and the response to a rejected increment.
!
!>### History
!>* 20.12.2026, J. Machacek - Add regression tests for the standalone Soft Soil UMAT
!
!=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~
program verify
  use point_driver_, only: point, rk
  use, intrinsic :: ieee_arithmetic, only: ieee_is_finite, ieee_value, ieee_quiet_nan
  implicit none
  type(point) :: initial,pt,other,saved
  real(rk) :: de(6),g,pc
  integer :: i
  character(40) :: option
  initial%props(1:initial%nprops)=[0.05_rk,0.01_rk,0.15_rk,0._rk,25._rk,0._rk,0._rk,1._rk]
  initial%stress(1:3)=-100.0_rk
  de=0.0_rk
  call get_command_argument(1,option)
  if (option=='--bad-state') then
    initial%nstatv=initial%nstatv-1
    call initial%advance(de)
    stop
  end if
  if (option=='--bad-props') then
    initial%props(2)=0
    call initial%advance(de)
    stop
  end if

  ! A preprocessing call only requests a tangent.
  pt=initial
  pt%inc=0
  call pt%advance(de)
  if (any(pt%state/=0) .or. any(pt%stress/=initial%stress)) error stop 'KINC=0 wrote history'
  g=3*(1-2*pt%props(3))*100/(pt%props(2)*2*(1+pt%props(3)))
  call near(pt%tangent(4,4),g,1.e-7_rk,'elastic tangent')

  ! A prescribed cap keep a tiny shear probe elastic.
  do i=4,6
    pt=initial
    pt%state(1)=300.0_rk
    de=0
    de(i)=1.e-7_rk
    call pt%advance(de)
    call near(pt%stress(i),g*de(i),1.e-10_rk,'engineering shear')
    call near(pt%state(1),300.0_rk,1.e-8_rk,'prescribed cap')
  end do

  ! The same embedded in-plane strain history must produce the same state.
  pt=initial
  other=initial
  other%ntens=4
  de=[0._rk,-2.e-5_rk,0._rk,1.e-5_rk,0._rk,0._rk]
  do i=1,20
    call pt%advance(de)
    call other%advance(de)
    if (pt%pnewdt<1 .or. other%pnewdt<1) error stop 'plane strain cutback'
    call near(maxval(abs(pt%stress(1:4)-other%stress(1:4))),0._rk,1.e-6_rk,'plane strain')
    call near(maxval(abs(pt%state-other%state)),0._rk,1.e-6_rk,'plane strain history')
  end do

  saved=pt
  de(4)=ieee_value(0.0_rk,ieee_quiet_nan)
  call pt%advance(de)
  if (pt%pnewdt/=0.25_rk .or. any(pt%state/=saved%state) .or. any(pt%stress/=saved%stress)) error stop 'cutback'
  pt%pnewdt=0.1_rk
  call pt%advance(de)
  if (pt%pnewdt/=0.1_rk) error stop 'host cutback overwritten'

  pt=saved
  de=1
  call pt%advance(de)
  if (pt%pnewdt/=0.25_rk .or. any(pt%state/=saved%state) .or. any(pt%stress/=saved%stress)) error stop 'large step'
  pt=initial
  de=0
  de(1:3)=-2.e-5_rk
  do i=1,100
    call pt%advance(de)
    call near(pt%state(2),100*exp(-3*i*de(1)/pt%props(1)),0.002_rk,'virgin compression')
    call near(pt%state(1),100*exp(-pt%state(6)/(pt%props(1)-pt%props(2))),1.e-6_rk,'hardening law')
  end do
  pc=pt%state(1)
  call near(pc,112.748061_rk,1.e-5_rk,'native compression')
  pt%step=2
  pt%inc=1
  de(1:3)=5.e-6_rk
  do i=1,20
    call pt%advance(de)
    call near(pt%state(1),pc,1.e-8_rk,'unloading cap')
  end do
  call near(pt%state(2),109.413388_rk,1.e-5_rk,'native unloading')
  if (pt%state(5)<=1) error stop 'OCR on unloading'

  ! The constant-volume path reaches the Mohr-Coulomb failure line.
  pt=initial
  de(1:3)=[0.5_rk,-1._rk,0.5_rk]*1.e-4_rk
  do i=1,400
    call pt%advance(de)
  end do
  g=sin(pt%props(5)*acos(-1.0_rk)/180.0_rk)
  call near(-pt%stress(2)*(1-g)+pt%stress(1)*(1+g),0._rk,1.e-6_rk,'failure')
  if (pt%state(7)<=0) error stop 'shear mechanism inactive'
  print '(a)', 'PASS Soft Soil material-point checks'

contains
  !=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~
  !
  !> author: Jan Machacek, jan-machacek@outlook.com
  !> date: 20.12.2026
  !
  !> Check that a numerical result is finite and agrees with its reference value.
  !
  !>### History
  !>* 20.12.2026, J. Machacek - Check absolute tolerances for the reference paths
  !
  subroutine near(actual,target,tol,label)
    real(rk), intent(in) :: actual,target,tol
    character(*), intent(in) :: label
    if (.not.ieee_is_finite(actual) .or. abs(actual-target)>tol) then
      print *,label,actual,' expected ',target
      error stop 1
    end if
  end subroutine near
end program verify
