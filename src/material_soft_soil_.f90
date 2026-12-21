!=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~
!                                          numgeo
!                Copyright (C) 2018-2026 Jan Machacek, Patrick Staubach
!=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~
!
! MODULE: material_soft_soil_
!
!> author: Jan Machacek, jan-machacek@outlook.com
!> date: 20.12.2026
!
! DESCRIPTION:
!> Rate-independent Soft Soil model for effective stresses in plane strain, axisymmetry and three dimensions.
!> Pressure-dependent isotropic elasticity, associated compression cap and non-associated Mohr-Coulomb shear.
!> Stress and normal strain are tension positive at the material interface. The local return uses positive
!> compression in principal axes. All pressures, cohesion and elastic moduli use the same stress unit.
!>
!> Reference: PLAXIS 3D 2026.1 Material Models Manual, chapter 10, Soft Soil model.
!
!>### History
!>* 20.12.2026, J. Machacek - Implement pressure-dependent elasticity and the multisurface stress update
!>                          - Evaluate the edge tangent independently of the Hardening Soil models
!>* 20.12.2026, J. Machacek - Provide the material update through the UMAT interface
!
!=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~=~
module material_soft_soil_
  use precision_, only: ik, rk
  use, intrinsic :: ieee_arithmetic, only: ieee_is_finite
  implicit none
  private

  public :: soft_soil, validate_soft_soil, nprops_soft_soil, soft_soil_state_indices

  ! Material parameters and state variables follow the native numgeo order.
  integer(ik), parameter :: nprops_soft_soil = 8_ik
  integer(ik), parameter :: i_precon = 1_ik, i_p = 2_ik, i_q = 3_ik, i_peq = 4_ik, i_ocr = 5_ik
  integer(ik), parameter :: i_vol_pl = 6_ik, i_dev_pl = 7_ik, i_eur = 8_ik
  integer(ik), parameter :: soft_soil_state_indices(*) = [i_precon, i_p, i_q, i_peq, i_ocr, i_vol_pl, i_dev_pl, i_eur]
  integer(ik), parameter :: nstate = size(soft_soil_state_indices,kind=ik)

  type material_properties_ty_
    real(rk) :: lambda_star    ! modified compression index
    real(rk) :: kappa_star     ! modified swelling index
    real(rk) :: nu             ! unloading and reloading Poisson ratio
    real(rk) :: shift          ! cohesion times cotangent of the friction angle
    real(rk) :: p_min          ! minimum pressure for the elastic stiffness
    real(rk) :: m2             ! squared cap aspect ratio
    real(rk) :: strength       ! shear intercept in the principal stress plane
    real(rk) :: a(3)           ! coefficients of the modified deviatoric stress
    real(rk) :: normal(3)      ! gradient of the shear yield function
    real(rk) :: flow(3)        ! gradient of the plastic potential
  contains
    procedure :: collect => material_collect_properties
  end type material_properties_ty_

  ! Integration controls. Strain lengths and the perturbation scale with kappa*.
  real(rk), parameter :: max_strain_ratio = 16.0_rk, substep_ratio = 0.025_rk, perturbation = 1.0e-6_rk
  real(rk), parameter :: tolerance = 2.0e-11_rk, max_exponent = 40.0_rk
  integer(ik), parameter :: refinement_limit = 512_ik, max_iterations = 25_ik, max_backtracks = 12_ik
  integer(ik), parameter :: cap = 1_ik, shear = 2_ik, tension = 4_ik

  contains

  !=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~
  !
  !> author: Jan Machacek, jan-machacek@outlook.com
  !> date: 20.12.2026
  !
  !> Check the input parameters and the denominator of the normally consolidated cap relation.
  !> K0nc = 0 requests the normally consolidated earth pressure coefficient after Jaky.
  !
  !>### History
  !>* 20.12.2026, J. Machacek - Validate the compression indices, strength and cap geometry
  !
  subroutine validate_soft_soil(props,message)
    implicit none

    real(rk), intent(in) :: props(nprops_soft_soil)

    character(*), intent(out) :: message
    type(material_properties_ty_) :: mat
    message = ""

    if (.not. all(ieee_is_finite(props)) .or. props(1) <= props(2) .or. props(2) <= 0.0_rk .or. &
        props(3) < 0.0_rk .or. props(3) >= 0.5_rk .or. props(4) < 0.0_rk .or. props(5) <= 0.0_rk .or. &
        props(5) >= 90.0_rk .or. props(6) < 0.0_rk .or. props(6) > props(5) .or. &
        props(7) < 0.0_rk .or. props(7) >= 1.0_rk .or. props(8) <= 0.0_rk) then
      message = 'Soft-Soil requires lambda* > kappa* > 0, 0 <= nu_ur < 0.5, c >= 0, ' // &
                       '0 < phi < 90, 0 <= psi <= phi (degrees), 0 <= K0nc < 1 and p_min > 0.'
      return
    end if
    call mat%collect(props)
    if (mat%m2 <= 0.0_rk .or. .not. ieee_is_finite(mat%m2)) then
      message = 'Soft-Soil: K0nc, nu_ur and lambda*/kappa* give an inadmissible cap aspect ratio.'
      return
    end if
  end subroutine validate_soft_soil

  !=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~
  !
  !> author: Jan Machacek, jan-machacek@outlook.com
  !> date: 20.12.2026
  !
  !> Collect the eight input values. Angles enter in degrees. The cohesion shift has stress units.
  !> The vector a gives the modified deviatoric stress in ordered, compression-positive principal axes.
  !
  !>### History
  !>* 20.12.2026, J. Machacek - Derive the cap aspect ratio and the normals of the shear surface and potential
  !
  subroutine material_collect_properties(mat,props)
    use numgeo_compatibility_, only: pi
    implicit none

    real(rk), parameter :: rad = pi/180.0_rk
    real(rk), intent(in) :: props(nprops_soft_soil)
    class(material_properties_ty_), intent(out) :: mat
    real(rk) :: sp, sd, alpha, k, ratio, den, nu

    mat%lambda_star = props(1)
    mat%kappa_star = props(2)
    nu = props(3)
    mat%nu = nu
    sp = sin(rad*props(5))
    sd = sin(rad*props(6))
    k = props(7)
    if (k == 0.0_rk) k = 1.0_rk-sp
    mat%p_min = props(8)
    mat%shift = props(4)/tan(rad*props(5))
    mat%strength = 2.0_rk*props(4)*cos(rad*props(5))
    alpha = (3.0_rk+sp)/(3.0_rk-sp)
    mat%a = [1.0_rk,alpha-1.0_rk,-alpha]
    mat%normal = [1.0_rk-sp,0.0_rk,-1.0_rk-sp]
    mat%flow = [1.0_rk-sd,0.0_rk,-1.0_rk-sd]
    ratio = mat%lambda_star/mat%kappa_star
    den = (1.0_rk+2.0_rk*k)*(1.0_rk-2.0_rk*nu)*ratio-(1.0_rk-k)*(1.0_rk+nu)
    mat%m2 = -1.0_rk
    if (den > 0.0_rk) mat%m2 = 9.0_rk*(((1.0_rk-k)/(1.0_rk+2.0_rk*k))**2 + &
                           (1.0_rk-k)*(1.0_rk-2.0_rk*nu)*(ratio-1.0_rk)/den)
  end subroutine material_collect_properties

  !=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~
  !
  !> author: Jan Machacek, jan-machacek@outlook.com
  !> date: 20.12.2026
  !
  !> Equivalent pressure on the compression cap. The lower bound regularises the divisor at the apex
  !> of the cohesionless surface. It does not impose a lower bound on the returned stress.
  !
  !>### History
  !>* 20.12.2026, J. Machacek - Evaluate the equivalent cap pressure
  !
  pure real(rk) function equivalent_pressure(mat,s) result(pe)
    implicit none

    type(material_properties_ty_), intent(in) :: mat
    real(rk), intent(in) :: s(3)
    real(rk) :: p

    p = sum(s)/3.0_rk
    pe = p + dot_product(mat%a,s)**2/(mat%m2*max(p+mat%shift,epsilon(1.0_rk)*mat%p_min))
  end function equivalent_pressure

  !=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~
  !
  !> author: Jan Machacek, jan-machacek@outlook.com
  !> date: 20.12.2026
  !
  !> Update effective stresses and state variables in Voigt order. The caller supplies engineering shear strains.
  !> The first call encloses the initial stress in the cap. A prescribed larger cap is retained.
  !> On a cutback, stress and statev keep their input values. The caller discards the trial tangent.
  !
  !>### History
  !>* 20.12.2026, J. Machacek - Integrate the increment and commit the state only after the tangent succeeds
  !>* 20.12.2026, J. Machacek - Treat null modes at repeated principal stresses under traction control
  !
  subroutine soft_soil(stress,statev,dds_dde,dstrain,ntens,props,request_cutback)
    use numgeo_compatibility_, only: cartesian_to_principal_stress
    use numgeo_compatibility_, only: edge_tangent
    implicit none

    integer(ik), intent(in) :: ntens
    real(rk), intent(inout) :: stress(ntens)         !! effective stress at the integration point
    real(rk), intent(inout) :: statev(:)             !! cap, stress invariants, plastic strains and unloading modulus
    real(rk), intent(out) :: dds_dde(ntens,ntens)   !! stress derivative with respect to the engineering strain increment
    real(rk), intent(in) :: dstrain(ntens)          !! strain increment in Voigt order
    real(rk), intent(in) :: props(nprops_soft_soil) !! lambda*, kappa*, nu_ur, c, phi, psi, K0nc and p_min
    logical, intent(out) :: request_cutback         !! repeat with a smaller increment if the local path failed

    type(material_properties_ty_) :: mat
    real(rk) :: sig(ntens), start(nstate), sv(nstate), sp(ntens), sm(ntens), dv(ntens), tmp(nstate)
    real(rk) :: principal(3), v(3,3), el(ntens,ntens), eps, length, delta
    integer(ik) :: nsub, i
    logical :: ok, plastic, dummy

    request_cutback = .true.
    if (ntens /= 4_ik .and. ntens /= 6_ik) then
      return
    end if
    if (size(statev,kind=ik) < nstate) then
      return
    end if
    call mat%collect(props)
    start = statev(1:nstate)
    if (start(i_precon) < 0.0_rk .or. .not. ieee_is_finite(start(i_precon))) then
      return
    end if
    if (.not. all(ieee_is_finite(stress)) .or. .not. all(ieee_is_finite(dstrain))) return
    if (start(i_eur) == 0.0_rk) then
      call cartesian_to_principal_stress(ntens,stress,v(:,1),v(:,2),v(:,3),principal(1),principal(2),principal(3))
      start(i_precon) = max(start(i_precon),equivalent_pressure(mat,-principal),mat%p_min)
    end if
    length = sqrt(sum(dstrain(1:3)**2)+0.5_rk*sum(dstrain(4:)**2))
    if (.not. ieee_is_finite(length) .or. length > max_strain_ratio*mat%kappa_star) return
    delta = substep_ratio*mat%kappa_star
    nsub = max(1_ik,ceiling(length/delta,kind=ik))
    do
      call integrate_increment(mat,ntens,stress,start,dstrain,nsub,sig,sv,dds_dde,plastic,ok)
      if (ok) exit
      if (nsub >= refinement_limit) return
      nsub = 2_ik*nsub
    end do

    ! Central differences include rotation of the principal directions and pressure-dependent
    ! stiffness on the complete substep path. Do not perturb the initial state or subdivision.
    if (plastic .or. nsub > 1_ik) then
      eps = perturbation*mat%kappa_star
      do i = 1_ik, ntens
        dv = dstrain
        dv(i) = dstrain(i)+eps
        call integrate_increment(mat,ntens,stress,start,dv,nsub,sp,tmp,el,dummy,ok)
        if (.not. ok) return
        dv(i) = dstrain(i)-eps
        call integrate_increment(mat,ntens,stress,start,dv,nsub,sm,tmp,el,dummy,ok)
        if (.not. ok) return
        dds_dde(:,i) = (sp-sm)/(2.0_rk*eps)
      end do
    end if
    ! At a repeated principal stress the return may remove both in-plane deviatoric modes.
    ! Restore stiffness only in these null modes for the global equilibrium iteration.
    if (plastic) call edge_tangent(sig,ntens,dds_dde,sv(i_eur)/(2.0_rk*(1.0_rk+mat%nu)))
    if (.not. all(ieee_is_finite(dds_dde))) return
    stress = sig
    statev(1:nstate) = sv
    request_cutback = .false.
  end subroutine soft_soil

  !=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~
  !
  !> author: Jan Machacek, jan-machacek@outlook.com
  !> date: 20.12.2026
  !
  !> Integrate a prescribed number of equal strain increments from the same starting state. Each predictor
  !> uses the current mean effective stress. The correction in principal axes uses positive compression.
  !> The final state contains conventional q as well as the equivalent pressure of the modified cap.
  !
  !>### History
  !>* 20.12.2026, J. Machacek - Accumulate cap compaction and plastic shear strain along the substeps
  !
  subroutine integrate_increment(mat,ntens,s0,sv0,dstrain,nsub,sig,sv,el,plastic,ok)
    use numgeo_compatibility_, only: Isym, cartesian_to_principal_stress, principal_to_cartesian_stress
    implicit none

    type(material_properties_ty_), intent(in) :: mat
    integer(ik), intent(in) :: ntens, nsub
    real(rk), intent(in) :: s0(ntens), sv0(nstate), dstrain(ntens)
    real(rk), intent(out) :: sig(ntens), sv(nstate), el(ntens,ntens)
    logical, intent(out) :: plastic, ok
    real(rk) :: p, bulk, young, shear2, v(3,3), tr(3), s(3), pc, epsv, gamma
    integer(ik) :: j
    logical :: yielded

    sig = s0
    sv = sv0
    plastic = .false.
    ok = .false.
    do j = 1_ik, nsub
      p = -sum(sig(1:3))/3.0_rk
      bulk = max(p+mat%shift,mat%p_min)/mat%kappa_star
      young = 3.0_rk*(1.0_rk-2.0_rk*mat%nu)*bulk
      shear2 = young/(1.0_rk+mat%nu)
      ! Isym contains one half in the shear positions of the engineering strain vector.
      el = shear2*Isym(1:ntens,1:ntens)
      el(1:3,1:3) = el(1:3,1:3) + young*mat%nu/((1.0_rk-2.0_rk*mat%nu)*(1.0_rk+mat%nu))
      sig = sig + matmul(el,dstrain)/real(nsub,rk)
      if (.not. all(ieee_is_finite(sig))) then
        ok = .false.
        return
      end if
      call cartesian_to_principal_stress(ntens,sig,v(:,1),v(:,2),v(:,3),tr(1),tr(2),tr(3))
      tr = -tr
      call plastic_corrector(mat,bulk,shear2,tr,sv(i_precon),s,pc,epsv,gamma,yielded,ok)
      if (.not. ok) return
      if (yielded) then
        plastic = .true.
        call principal_to_cartesian_stress(-s(1),-s(2),-s(3),v(:,1),v(:,2),v(:,3),ntens,sig)
      end if
      sv(i_precon) = pc
      sv(i_vol_pl) = sv(i_vol_pl)-epsv
      sv(i_dev_pl) = sv(i_dev_pl)+gamma
    end do
    sv(i_p) = sum(s)/3.0_rk
    sv(i_q) = sqrt(1.5_rk*sum((s-sv(i_p))**2))
    sv(i_peq) = equivalent_pressure(mat,s)
    sv(i_ocr) = pc/max(sv(i_peq),mat%p_min*epsilon(1.0_rk))
    sv(i_eur) = 3.0_rk*(1.0_rk-2.0_rk*mat%nu)*max(sv(i_p)+mat%shift,mat%p_min)/mat%kappa_star
    ok = all(ieee_is_finite(sig)) .and. all(ieee_is_finite(sv))
  end subroutine integrate_increment

  !=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~
  !
  !> author: Jan Machacek, jan-machacek@outlook.com
  !> date: 20.12.2026
  !
  !> Return to the cap, Mohr-Coulomb surface and tensile cut-off. Enumerate the non-empty active sets.
  !> The five stress-like unknowns are p, modified q, the cap multiplier times K, and the shear and
  !> cut-off multipliers times 2G. A singular local system rejects the current active set.
  !
  !>### History
  !>* 20.12.2026, J. Machacek - Solve the active consistency equations with a damped Newton iteration
  !
  subroutine plastic_corrector(mat,bulk,g2,tr,pc0,s,pc,epsv,gamma,yielded,ok)
    use numgeo_compatibility_, only: simple_linear_solver
    implicit none

    type(material_properties_ty_), intent(in) :: mat
    real(rk), intent(in) :: bulk, g2, tr(3), pc0
    real(rk), intent(out) :: s(3), pc, epsv, gamma
    logical, intent(out) :: yielded, ok
    real(rk) :: tol, y(5), r(5), jac(5,5), delta(5), trial(5), r1(5), step, mag, f(3)
    real(rk) :: rhs(5)
    integer(ik) :: branch, mode, first, it, ls, info
    logical :: valid, active(3)

    tol = tolerance*max(mat%p_min,maxval(abs(tr)),mat%shift)
    s = tr
    pc = pc0
    epsv = 0.0_rk
    gamma = 0.0_rk
    f = [equivalent_pressure(mat,s)-pc, dot_product(mat%normal,s)-mat%strength, -s(3)]
    yielded = any(f > tol)
    ok = .not. yielded
    if (ok) return

    first = sum(merge([cap,shear,tension],0_ik,f>tol))
    ! Test the compression cap before the shear plane. After the cap return reaches failure the
    ! perfectly plastic shear potential governs the strain direction. The cap must enclose the
    ! resulting stress, including during dilation at fixed volume. Enforcing two consistency
    ! equations here produces spurious compaction and suppresses undrained dilatancy.
    if (first == cap+shear) first = cap

    do branch = 0_ik, cap+shear+tension
      mode = branch
      if (branch == 0_ik) mode = first
      if (branch == first) cycle
      active = btest(mode,[0_ik,1_ik,2_ik])
      y = 0.0_rk
      y(1) = max(0.0_rk,sum(tr)/3.0_rk)
      y(2) = max(0.0_rk,dot_product(mat%a,tr))
      if (.not. active(1)) y(2) = 0.0_rk
      do it = 1_ik, max_iterations
        call residual(y,r,jac,valid)
        if (.not. valid) exit
        mag = maxval(abs(r))
        if (mag <= tol) then
          if (minval(y(3:)) < -tol) exit
          if (mode == shear .and. y(4) > tol .and. maxval(f(2:3)) <= 4.0_rk*tol) then
            pc = max(pc,equivalent_pressure(mat,s))
          else if (maxval(f) > 4.0_rk*tol) then
            exit
          end if
          gamma = 2.0_rk*max(y(4),0.0_rk)/g2
          ok = .true.
          return
        end if
        rhs = -r
        call simple_linear_solver(jac,rhs,delta,5_ik,info)
        if (info /= 0_ik) exit
        if (.not. all(ieee_is_finite(delta))) exit
        step = 1.0_rk
        do ls = 1_ik, max_backtracks
          trial = y + step*delta
          call residual(trial,r1,jac,valid)
          if (valid .and. maxval(abs(r1)) < mag) exit
          step = 0.5_rk*step
        end do
        if (ls > max_backtracks) exit
        y = trial
      end do
    end do

  contains

    !=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~
    !
    !> author: Jan Machacek, jan-machacek@outlook.com
    !> date: 20.12.2026
    !
    !> Evaluate stress, cap pressure and yield functions at the candidate multipliers. Differentiate the
    !> projected principal stresses with respect to the five unknowns. Inactive rows fix a multiplier at zero.
    !
    !>### History
    !>* 20.12.2026, J. Machacek - Form the residual and its Jacobian for one active set
    !
    subroutine residual(x,res,j,good)
      implicit none

      real(rk), intent(in) :: x(5)
      real(rk), intent(out) :: res(5), j(5,5)
      logical, intent(out) :: good
      real(rk) :: u, z, h, b, ratio, hard, db(5), dh(5), ds(3,5), dep(5), flow(3)
      integer(ik) :: i

      good = .false.
      res = huge(1.0_rk)
      ratio = g2/bulk
      u = max(x(1)+mat%shift,epsilon(1.0_rk)*mat%p_min)
      if (active(1) .and. x(1)+mat%shift <= 0.0_rk) return
      z = 0.0_rk
      if (active(1)) z = x(2)/u
      h = 2.0_rk*z/mat%m2
      b = 1.0_rk-z*z/mat%m2
      db = 0.0_rk
      dh = 0.0_rk
      if (active(1)) then
        dh(1:2) = 2.0_rk*[-z,1.0_rk]/(mat%m2*u)
        db = -z*dh
      end if
      epsv = x(3)*b/bulk
      dep = x(3)*db/bulk
      dep(3) = b/bulk
      hard = epsv/(mat%lambda_star-mat%kappa_star)
      if (abs(hard) > max_exponent) return
      pc = pc0*exp(hard)
      flow = mat%flow+(1.0_rk/ratio-1.0_rk/3.0_rk)*sum(mat%flow)
      ds(:,1) = -x(3)*(db(1)+ratio*dh(1)*mat%a)
      ds(:,2) = -x(3)*(db(2)+ratio*dh(2)*mat%a)
      ds(:,3) = -b-ratio*h*mat%a
      ds(:,4) = -flow
      ds(:,5) = 1.0_rk/ratio-1.0_rk/3.0_rk
      ds(3,5) = ds(3,5)+1.0_rk
      s = tr+matmul(ds(:,3:5),x(3:5))
      ! Projection onto S1 >= S2 >= S3. Pool adjacent violated eigenvalues and their
      ! derivatives. The pooled flow lies in the normal cone at a triaxial edge.
      if (s(1) < s(2)) then
        call project_edge(1_ik,2_ik,ds)
        if (s(2) < s(3)) call project_edge(1_ik,3_ik,ds)
      else if (s(2) < s(3)) then
        call project_edge(2_ik,3_ik,ds)
        if (s(1) < s(2)) call project_edge(1_ik,3_ik,ds)
      end if
      f = [equivalent_pressure(mat,s)-pc,dot_product(mat%normal,s)-mat%strength,-s(3)]
      res(1) = x(1)-sum(s)/3.0_rk
      res(2) = x(2)-dot_product(mat%a,s)
      j(1,:) = -sum(ds,dim=1)/3.0_rk
      j(1,1) = j(1,1)+1.0_rk
      j(2,:) = -matmul(mat%a,ds)
      j(2,2) = j(2,2)+1.0_rk
      res(3) = x(1)+x(2)*z/mat%m2-pc
      j(3,:) = -pc*dep/(mat%lambda_star-mat%kappa_star)
      j(3,1) = j(3,1)+b
      j(3,2) = j(3,2)+h
      res(4:5) = f(2:3)
      j(4,:) = matmul(mat%normal,ds)
      j(5,:) = -ds(3,:)
      do i = 3_ik, 5_ik
        if (active(i-2)) cycle
        res(i) = x(i)
        j(i,:) = 0.0_rk
        j(i,i) = 1.0_rk
      end do
      good = all(ieee_is_finite(res)) .and. all(ieee_is_finite(j))
    end subroutine residual

    !=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~
    !
    !> author: Jan Machacek, jan-machacek@outlook.com
    !> date: 20.12.2026
    !
    !> Project an unordered principal stress pair or triple onto its common value. The same projection
    !> is applied to the stress derivatives so the Newton matrix follows the active edge.
    !
    !>### History
    !>* 20.12.2026, J. Machacek - Enforce principal stress order at an edge or the apex
    !
    subroutine project_edge(lo,hi,ds)
      implicit none

      integer(ik), intent(in) :: lo,hi
      real(rk), intent(inout) :: ds(3,5)
      integer(ik) :: k
      real(rk) :: row(5)

      s(lo:hi) = sum(s(lo:hi))/real(hi-lo+1_ik,rk)
      row = sum(ds(lo:hi,:),dim=1)/real(hi-lo+1_ik,rk)
      do k = lo, hi
        ds(k,:) = row
      end do
    end subroutine project_edge

  end subroutine plastic_corrector

end module material_soft_soil_
