%% Inputs for MSR_Axial_Shape_Beff_System.slx
% Axial power-shape change -> flow-effective Beff -> point kinetics ->
% lumped primary/secondary thermal system.
%
% Sign convention:
%   delta_zP_cm > 0 : power shifts to upper +z / outlet
%   Beff_loss_pcm > 0: flow-effective Beff decreases

%% Simulation settings
if ~exist("t_stop", "var"); t_stop = 180.0; end
if ~exist("max_step", "var"); max_step = 2.0e-2; end
if ~exist("enable_shape_beff", "var"); enable_shape_beff = 1.0; end

%% Default axial-shape event: largest-loss Serpent neighborhood
if ~exist("shape_event_time_s", "var"); shape_event_time_s = 30.0; end
if ~exist("delta_zP_initial_cm", "var"); delta_zP_initial_cm = 0.0; end
if ~exist("delta_zP_final_cm", "var"); delta_zP_final_cm = 7.3258085888; end
if ~exist("D_L2_initial_percent", "var"); D_L2_initial_percent = 0.0; end
if ~exist("D_L2_final_percent", "var"); D_L2_final_percent = 21.5025632579; end

% Consolidated 118-case external-drum regression:
% Beff loss [pcm] = 3.144881*delta_zP[cm] + 0.146873*D_L2[%]
shape_loss_dz_coefficient_pcm_per_cm = 3.14488060;
shape_loss_L2_coefficient_pcm_per_percent = 0.14687341;
shape_model_rmse_pcm = 1.299;
shape_loss_min_pcm = -30.0;
shape_loss_max_pcm = 35.0;

%% External reactivity input; zero isolates the axial-shape effect
if ~exist("rho_external_step_time_s", "var"); rho_external_step_time_s = 90.0; end
if ~exist("rho_external_initial_pcm", "var"); rho_external_initial_pcm = 0.0; end
if ~exist("rho_external_final_pcm", "var"); rho_external_final_pcm = 0.0; end
rho_external_initial = rho_external_initial_pcm * 1.0e-5;
rho_external_final = rho_external_final_pcm * 1.0e-5;

%% Serpent reference delayed-neutron data
% Reference: B1_span120_10zone_allout_reference
% Static BETA_EFF and LAMBDA are read from the completed Serpent result.
Lambda = 1.81231e-5;  % prompt neutron generation time [s]
lambda_eff = [0.0133629 0.0325483 0.121193 0.307026 0.866104 2.90957];
beta_static = 0.00729564;
beta_flow_reference = 0.004856283989279689;
beta_flow_group_reference = [ ...
    9.03291435301724e-05, ...
    5.067326588779158e-04, ...
    5.986243301755480e-04, ...
    1.981018389402180e-03, ...
    1.155506088026607e-03, ...
    5.240733792672655e-04];
beta_flow_group_fraction = beta_flow_group_reference / beta_flow_reference;

assert(abs(sum(beta_flow_group_reference) - beta_flow_reference) < 1e-12, ...
    "Reference delayed groups do not sum to beta_flow_reference.");

n0 = 1.0;
C0_eff = beta_flow_group_reference ./ (Lambda .* lambda_eff) * n0;

% Fixed compensation for the reference circulating-fuel state.  Shape
% loss then appears through the delayed source, not as a duplicated input.
rho_circulation_bias = beta_static - beta_flow_reference;

%% Lumped primary-secondary thermal system
if ~exist("P_rated_MW", "var"); P_rated_MW = 100.0; end
P_rated_W = P_rated_MW * 1.0e6;

if ~exist("T_core_initial_C", "var"); T_core_initial_C = 650.0; end
if ~exist("T_primary_initial_C", "var"); T_primary_initial_C = 600.0; end
if ~exist("T_secondary_initial_C", "var"); T_secondary_initial_C = 550.0; end
if ~exist("T_sink_C", "var"); T_sink_C = 500.0; end

% Nominal 100 MW heat transfer at 50 K across each thermal resistance.
if ~exist("K_primary_W_per_K", "var"); K_primary_W_per_K = 2.0e6; end
if ~exist("UA_hx_W_per_K", "var"); UA_hx_W_per_K = 2.0e6; end
if ~exist("K_load_W_per_K", "var"); K_load_W_per_K = 2.0e6; end

% Lumped heat capacities; selected for a transparent system-level demo.
if ~exist("C_core_J_per_K", "var"); C_core_J_per_K = 2.0e7; end
if ~exist("C_primary_J_per_K", "var"); C_primary_J_per_K = 4.0e7; end
if ~exist("C_secondary_J_per_K", "var"); C_secondary_J_per_K = 6.0e7; end

% Existing project value from the lumped MSR thermal-feedback model.
if ~exist("alpha_fuel_pcm_per_K", "var"); alpha_fuel_pcm_per_K = -10.8; end
T_core_reference_C = T_core_initial_C;

%% Useful predicted values
shape_loss_target_pcm = min(max(enable_shape_beff * ( ...
    shape_loss_dz_coefficient_pcm_per_cm * delta_zP_final_cm + ...
    shape_loss_L2_coefficient_pcm_per_percent * D_L2_final_percent), ...
    shape_loss_min_pcm), shape_loss_max_pcm);
beta_eff_target_pcm = beta_flow_reference * 1.0e5 - shape_loss_target_pcm;
rho_shape_equivalent_target_pcm = -shape_loss_target_pcm;

fprintf("\nMSR axial-shape/Beff system input\n");
fprintf("  delta_zP / D_L2 target : %+.4f cm / %.4f %%\n", ...
    delta_zP_final_cm, D_L2_final_percent);
fprintf("  predicted shape loss   : %+.4f pcm (model RMSE %.3f pcm)\n", ...
    shape_loss_target_pcm, shape_model_rmse_pcm);
fprintf("  reference/target Beff  : %.4f / %.4f pcm\n", ...
    beta_flow_reference * 1.0e5, beta_eff_target_pcm);

