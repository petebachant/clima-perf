# Most expensive GPU kernels in the nightly AMIP

From the 2026-12-31 nightly, [build 1721](https://buildkite.com/clima/climacoupler-coarse-nightly-amip/builds/1721) of `climacoupler-coarse-nightly-amip` at ClimaCoupler.jl `fc17bbf1`: the Nsight Systems kernel summary of the profiled steps of the `amip_progedmf_1m_land_he16` configuration, 3,276 ms of GPU kernel time in all. The top 25 of 330 kernels are shown; `results/amip-gpu-kernels-latest.csv` has them all.

| # | Kernel | Source | GPU time (%) | Total (ms) | Calls | Avg (µs) |
|--:|---|---|--:|--:|--:|--:|
| 1 | `run_coupled_1m_edmfx_worklist` | `ClimaAtmos src_parameterized_tendencies_microphysics_coupled_sweep_worklist_1m.jl:630` | 21.9 | 718.5 | 3,160 | 227.4 |
| 2 | `launch_column_kernel` | `ClimaAtmos src_prognostic_equations_column_physics_edmf_step.jl:376` | 11.5 | 375.8 | 440 | 854.1 |
| 3 | `call_f_from_thread` |  | 10.7 | 351.6 | 6,320 | 55.6 |
| 4 | `run_coupled_1m_edmfx_worklist` | `ClimaAtmos src_parameterized_tendencies_microphysics_coupled_sweep_worklist_1m.jl:642` | 7.9 | 260.2 | 3,160 | 82.3 |
| 5 | `launch_cov_cache_cf_edmf` | `ClimaAtmos src_parameterized_tendencies_microphysics_cloud_fraction.jl:1785` | 3.9 | 127.4 | 100 | 1,273.8 |
| 6 | `horizontal_advection_tendency` | `ClimaAtmos src_prognostic_equations_advection.jl:107` | 3.6 | 118.6 | 80 | 1,482.9 |
| 7 | `set_prognostic_edmf_nonequilibrium_quantities` | `ClimaAtmos src_cache_prognostic_edmf_precomputed_quantities.jl:412` | 3.1 | 100.5 | 200 | 502.5 |
| 8 | `invert_jacobian` | `ClimaAtmos src_prognostic_equations_implicit_block_tridiagonal_jacobian.jl:376` | 2.4 | 77.3 | 60 | 1,287.6 |
| 9 | `dss_pairs_internal` | `ClimaCore src_Fields_Fields.jl:702` | 2.3 | 75.5 | 1,200 | 62.9 |
| 10 | `group_solve_CUDA` |  | 2.3 | 73.7 | 1 | 73,707.8 |
| 11 | `group_solve_CUDA` |  | 1.8 | 59.8 | 1 | 59,754.1 |
| 12 | `apply_hyperdiffusion_tendency` | `ClimaAtmos src_prognostic_equations_hyperdiffusion.jl:369` | 1.7 | 57.2 | 80 | 715.0 |
| 13 | `prep_hyperdiffusion_tendency` | `ClimaAtmos src_prognostic_equations_hyperdiffusion.jl:187` | 1.5 | 50.0 | 80 | 625.4 |
| 14 | `viscous_sponge_tendency` | `ClimaAtmos src_parameterized_tendencies_sponge_viscous_sponge.jl:83` | 1.4 | 46.3 | 80 | 578.2 |
| 15 | `enforce_edmf_updraft_constraints` | `ClimaAtmos src_prognostic_equations_mass_flux_closures.jl:317` | 0.8 | 25.7 | 80 | 321.1 |
| 16 | `assemble_block_rows` | `ClimaAtmos src_prognostic_equations_implicit_block_tridiagonal_jacobian.jl:218` | 0.7 | 24.0 | 60 | 400.8 |
| 17 | `gpu_broadcast_kernel_linear` |  | 0.7 | 23.8 | 900 | 26.5 |
| 18 | `invert_jacobian` | `ClimaAtmos src_prognostic_equations_implicit_block_tridiagonal_jacobian.jl:356` | 0.7 | 23.5 | 420 | 56.0 |
| 19 | `gpu_broadcast_kernel_linear` |  | 0.7 | 23.2 | 740 | 31.4 |
| 20 | `gpu_broadcast_kernel_linear` |  | 0.7 | 21.7 | 380 | 57.1 |
| 21 | `additional_tendency` | `ClimaAtmos src_prognostic_equations_remaining_tendency.jl:161` | 0.6 | 21.0 | 80 | 261.9 |
| 22 | `update_advection_jacobian` | `ClimaAtmos src_prognostic_equations_implicit_manual_sparse_jacobian.jl:384` | 0.6 | 20.5 | 60 | 341.7 |
| 23 | `set_buoyancy_gradient_inputs` | `ClimaAtmos src_prognostic_equations_eddy_diffusion_closures.jl:383` | 0.6 | 19.6 | 100 | 196.1 |
| 24 | `gpu_broadcast_kernel_linear` |  | 0.6 | 19.4 | 900 | 21.5 |
| 25 | `explicit_vertical_advection_tendency` | `ClimaAtmos src_prognostic_equations_advection.jl:261` | 0.6 | 19.3 | 80 | 241.3 |
