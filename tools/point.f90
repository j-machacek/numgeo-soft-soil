!> author: Jan Machacek, jan-machacek@outlook.com
!>* 20.12.2026, J. Machacek - Exercise the public UMAT at a single material point

module point_driver
  use ngss_precision, only: rk
  implicit none
  type point
    character(80) :: name='SOFT-SOIL'
    integer :: ntens=6, nprops=8, nstatv=8, step=1, inc=1
    real(rk) :: props(8)=0, stress(6)=0, state(8)=0, strain(6)=0
    real(rk) :: tangent(6,6)=0, pnewdt=10
  contains
    procedure :: advance
  end type point
contains

  !> author: Jan Machacek, jan-machacek@outlook.com
  !>* 20.12.2026, J. Machacek - Pass separate work arrays and the actual host dimensions
  subroutine advance(pt,de)
    class(point), intent(inout) :: pt
    real(rk), intent(in) :: de(6)
    integer :: n,jstep(4),i
    real(rk) :: d(pt%ntens,pt%ntens),thermal(6),rate(6),sse,spd,scd,rpl,drdt
    real(rk) :: identity(3,3),t(2),field(1),coords(3)
    external :: umat
    n=pt%ntens
    if (n/=4 .and. n/=6) error stop 'Point driver requires 4 or 6 stress components'
    if (pt%nstatv<1 .or. pt%nstatv>size(pt%state)) error stop 'Point driver state size'
    if (pt%nprops<1 .or. pt%nprops>size(pt%props)) error stop 'Point driver property count'
    jstep=[pt%step,1,0,0]
    t=real(pt%inc-1,rk)
    sse=0
    spd=0
    scd=0
    coords=0
    field=0
    identity=0
    do i=1,3
      identity(i,i)=1
    end do
    call umat(pt%stress,pt%state,d,sse,spd,scd,rpl,thermal,rate,drdt, &
              pt%strain,de,t,1.0_rk,0.0_rk,0.0_rk,field,field,pt%name,3,n-3,n,pt%nstatv, &
              pt%props,pt%nprops,coords,identity,pt%pnewdt,1.0_rk,identity,identity,1,1,1,1,jstep,pt%inc)
    pt%tangent(1:n,1:n)=d
    if (pt%pnewdt<1 .or. pt%inc==0) return
    pt%strain(1:n)=pt%strain(1:n)+de(1:n)
    pt%inc=pt%inc+1
  end subroutine advance
end module point_driver
