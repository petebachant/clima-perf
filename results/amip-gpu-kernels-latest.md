# Most expensive GPU kernels in the nightly AMIP

From the 2027-01-01 nightly, [build 1722](https://buildkite.com/clima/climacoupler-coarse-nightly-amip/builds/1722) of `climacoupler-coarse-nightly-amip` at ClimaCoupler.jl `bd6430a9`: the Nsight Systems kernel summary of the profiled steps of the `amip_progedmf_1m_land_he16` configuration, 3,296 ms of GPU kernel time in all. The top 25 of 331 kernels are shown; `results/amip-gpu-kernels-latest.csv` has them all.

| # | Kernel | Source | GPU time (%) | Total (ms) | Calls | Avg (µs) |
|--:|---|---|--:|--:|--:|--:|
| 1 | `run_coupled_1m_edmfx_worklist` | `ClimaAtmos src_parameterized_tendencies_microphysics_coupled_sweep_worklist_1m.jl:630` | 22.0 | 725.4 | 3,160 | 229.6 |
| 2 | `launch_column_kernel` | `ClimaAtmos src_prognostic_equations_column_physics_edmf_step.jl:376` | 11.4 | 376.6 | 440 | 855.8 |
| 3 | `call_f_from_thread` |  | 10.7 | 352.7 | 6,320 | 55.8 |
| 4 | `run_coupled_1m_edmfx_worklist` | `ClimaAtmos src_parameterized_tendencies_microphysics_coupled_sweep_worklist_1m.jl:642` | 7.9 | 260.5 | 3,160 | 82.4 |
| 5 | `launch_cov_cache_cf_edmf` | `ClimaAtmos src_parameterized_tendencies_microphysics_cloud_fraction.jl:1785` | 3.9 | 128.4 | 100 | 1,284.0 |
| 6 | `horizontal_advection_tendency` | `ClimaAtmos src_prognostic_equations_advection.jl:107` | 3.6 | 119.5 | 80 | 1,493.1 |
| 7 | `set_prognostic_edmf_nonequilibrium_quantities` | `ClimaAtmos src_cache_prognostic_edmf_precomputed_quantities.jl:412` | 3.1 | 101.3 | 200 | 506.7 |
| 8 | `invert_jacobian` | `ClimaAtmos src_prognostic_equations_implicit_block_tridiagonal_jacobian.jl:376` | 2.4 | 78.4 | 60 | 1,306.5 |
| 9 | `dss_pairs_internal` | `ClimaCore src_Fields_Fields.jl:702` | 2.3 | 75.7 | 1,200 | 63.1 |
| 10 | `group_solve_CUDA` |  | 2.2 | 73.8 | 1 | 73,762.9 |
| 11 | `group_solve_CUDA` |  | 1.8 | 60.2 | 1 | 60,220.8 |
| 12 | `apply_hyperdiffusion_tendency` | `ClimaAtmos src_prognostic_equations_hyperdiffusion.jl:369` | 1.7 | 57.7 | 80 | 720.9 |
| 13 | `prep_hyperdiffusion_tendency` | `ClimaAtmos src_prognostic_equations_hyperdiffusion.jl:187` | 1.5 | 50.6 | 80 | 633.1 |
| 14 | `viscous_sponge_tendency` | `ClimaAtmos src_parameterized_tendencies_sponge_viscous_sponge.jl:83` | 1.4 | 46.8 | 80 | 585.2 |
| 15 | `enforce_edmf_updraft_constraints` | `ClimaAtmos src_prognostic_equations_mass_flux_closures.jl:317` | 0.8 | 25.8 | 80 | 322.0 |
| 16 | `assemble_block_rows` | `ClimaAtmos src_prognostic_equations_implicit_block_tridiagonal_jacobian.jl:218` | 0.7 | 24.1 | 60 | 401.7 |
| 17 | `gpu_broadcast_kernel_linear` |  | 0.7 | 23.9 | 900 | 26.6 |
| 18 | `invert_jacobian` | `ClimaAtmos src_prognostic_equations_implicit_block_tridiagonal_jacobian.jl:356` | 0.7 | 23.5 | 420 | 56.0 |
| 19 | `gpu_broadcast_kernel_linear` |  | 0.7 | 23.4 | 740 | 31.6 |
| 20 | `gpu_broadcast_kernel_linear` |  | 0.7 | 21.9 | 380 | 57.7 |
| 21 | `additional_tendency` | `ClimaAtmos src_prognostic_equations_remaining_tendency.jl:161` | 0.6 | 21.1 | 80 | 263.4 |
| 22 | `update_advection_jacobian` | `ClimaAtmos src_prognostic_equations_implicit_manual_sparse_jacobian.jl:384` | 0.6 | 20.7 | 60 | 344.5 |
| 23 | `set_buoyancy_gradient_inputs` | `ClimaAtmos src_prognostic_equations_eddy_diffusion_closures.jl:383` | 0.6 | 19.8 | 100 | 197.7 |
| 24 | `gpu_broadcast_kernel_linear` |  | 0.6 | 19.5 | 900 | 21.7 |
| 25 | `explicit_vertical_advection_tendency` | `ClimaAtmos src_prognostic_equations_advection.jl:261` | 0.6 | 19.4 | 80 | 242.7 |
