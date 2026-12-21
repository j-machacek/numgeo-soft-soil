!=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~
!                                          numgeo
!                Copyright (C) 2018-2026 Jan Machacek, Patrick Staubach
!=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~
!
! PROGRAM: triaxial
!
!> author: Jan Machacek, jan-machacek@outlook.com
!> date: 20.12.2026
!
! DESCRIPTION:
!> Drained triaxial compression at constant radial effective pressure. Read the material
!> name, dimensions, properties, confinement, final axial compression and increment count
!> from standard input. Write the stress path and cap pressure as comma-separated values.
!
!>### History
!>* 20.12.2026, J. Machacek - Add the drained triaxial compression test
!
!=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~
program triaxial
  use point_driver_, only: point, rk
  use, intrinsic :: ieee_arithmetic, only: ieee_is_finite
  implicit none
  type(point) :: pt,trial
  real(rk) :: p0,axial,de(6),slope,residual
  integer :: count,i,it
  read(*,'(a)') pt%name
  read(*,*) pt%nprops,pt%nstatv
  if (pt%nprops<1 .or. pt%nprops>size(pt%props)) error stop 'Check the number of constants'
  read(*,*) pt%props(1:pt%nprops)
  read(*,*) p0,axial,count
  if (p0<=0 .or. axial<=0 .or. count<=0) error stop 'Use positive pressure, axial compression and increment count'
  pt%ntens=4
  pt%stress(1:3)=-p0
  de=0
  de(2)=-axial/count
  write(*,'(a)') 'axial_compression,volume_compression,p,q,cap'
  do i=1,count
    ! Re-evaluate the entire trial from the last accepted state on each Newton iteration.
    do it=1,60
      trial=pt
      de(3)=de(1)
      call trial%advance(de)
      if (trial%pnewdt<1) error stop 'UMAT requested a cutback. Increase the increment count.'
      residual=trial%stress(1)+p0
      if (abs(residual)<1.e-9_rk*p0) exit
      slope=trial%tangent(1,1)+trial%tangent(1,3)
      if (.not.ieee_is_finite(slope) .or. abs(slope)<epsilon(p0)) error stop 'Singular radial tangent'
      de(1)=de(1)-residual/slope
    end do
    if (it>60) error stop 'Confinement iteration did not converge'
    if (abs(trial%stress(3)+p0)>1.e-7_rk*p0) error stop 'Hoop pressure drift'
    pt=trial
    write(*,'(4(es20.11,","),es20.11)') -pt%strain(2),-sum(pt%strain(1:3)),pt%state(2),pt%state(3),pt%state(1)
  end do
end program triaxial
