function [data, loc, ei, pat] = generate_csv_stats_nsoz(db) 
% To smoothen the firing rate of spikes, we feed a gaussian function with 100 ms kernel (in data base we have (kernels= 200, 50 ms as well)
% to raster plot and we want to see the how the inhibitory and excitatory neurons are changing in
% term of firing before and after LVF in 3 different rigions separately and just in SOZ

length_raster = cellfun('length',db.Raster);
%length_raster = length(db.Raster{1});
max_length_raster = max(length_raster);
for i = 1:length(db.Raster)
db.Raster{i}(length(db.Raster{i})+1:max_length_raster)=0;
end

length_gaussian = cellfun('length',db.gaussian_100);
max_length_gaussian = max(length_gaussian);
for i = 1:length(db.gaussian_100)
db.gaussian_100{i}(length(db.gaussian_100{i})+1:max_length_gaussian)=0;
end

%% ALigne all Guassian functions to the start of LVF
for i = 1:207
    shift = db.T_LVF{i}(1)*10000;
    T_B = 0:max_length_raster-1;
    T_B = T_B - shift;
    ind = find(T_B > -150*10000  & T_B < max_length_raster-shift); 
    gaussian_100_new{i} = db.gaussian_100{i}(ind);
end

%% From end of LVF to the end of the maximum LVF should be NAN
     for i = 1:207 
        ind_end = find (T_B== (db.T_LVF{i}(2)* 10000 )+ 150*10000);
        gaussian_100_new{i}(ind_end :end) =NaN;
        if db.T_LVF{i}(1)* 10000 <150* 10000
            new_vec_100=[nan(1,(150* 10000 - db.T_LVF{i}(1)* 10000))  gaussian_100_new{i}];%we need to add NaN at the begining of those who has less than 100 sec
           gaussian_100_new{i} = new_vec_100;
            %figure; plot(T_B_new, gaussian_new{i});
        end
     end
     
 length_gaussian_100_new = cellfun('length',gaussian_100_new);
max_length_gaussian_100_new = max(length_gaussian_100_new);
for i = 1:length(length_gaussian_100_new)
gaussian_100_new{i}(length(gaussian_100_new{i})+1:max_length_gaussian_100_new)=NaN;
end    

% Hippocampus NSOZ 1 
% Entorhinal Cortex NSOZ 2
% Amygdala NSOZ 3

data=[];
ei=[];
loc=[];
pat_index=[];

Hippo_con_index =[40:43, 47, 57:61, 72:76, 98:99, 148:153, 187:193,203:207 ];
inhib_con_Hippo = [41	42	43	47	58	60	61	187];
for i = 1: length(inhib_con_Hippo)
    gaus_inhib_con_Hippo(i,:) = gaussian_100_new{inhib_con_Hippo(i)};
    temp_pat=db.patient(inhib_con_Hippo(i));
    temp_pat=cell2mat(temp_pat);
    pat_index=[pat_index temp_pat];
end
ex_con_Hippo = setdiff(Hippo_con_index, inhib_con_Hippo);

for i = 1: length(ex_con_Hippo)
   gaus_ex_con_Hippo(i,:) = gaussian_100_new{ex_con_Hippo(i)};
   temp_pat=db.patient(ex_con_Hippo(i));
   temp_pat=cell2mat(temp_pat);
   pat_index=[pat_index temp_pat];
end

hip_e=gaus_ex_con_Hippo(:,1:(10000*200));
hip_i=gaus_inhib_con_Hippo(:,1:(10000*200));

clear gaus_ex_con_hippo gaus_inhib_con_Hippo

ds_hip_e=[];
for i=1:27
temp=hip_e(i,:);
ds_hip_e(i,:)=downsample(temp,(10000/100));
end;
ds_hip_i=[];
for i=1:8
temp=hip_i(i,:);
ds_hip_i(i,:)=downsample(temp,(10000/100));
end;

clear hip_e hip_i

data_temp=vertcat(ds_hip_e,ds_hip_i);
data=vertcat(data, data_temp);
ei_temp=ones(35,1);
ei_temp(1:27)=0;
ei_temp(28:35)=1;
ei=vertcat(ei, ei_temp);
loc_temp=ones(35,1);
loc=vertcat(loc, loc_temp);

am_con_index =[5, 8,77:82, 93:97];
inhib_con_am = [77	79	82	95];
for i = 1: length(inhib_con_am)
    gaus_inhib_con_am(i,:) = gaussian_100_new{inhib_con_am(i)};
    temp_pat=db.patient(inhib_con_am(i));
    temp_pat=cell2mat(temp_pat);
    pat_index=[pat_index temp_pat];
end

ex_con_am = setdiff(am_con_index, inhib_con_am);
for i = 1: length(ex_con_am)
   gaus_ex_con_am(i,:) = gaussian_100_new{ex_con_am(i)};
   temp_pat=db.patient(ex_con_am(i));
   temp_pat=cell2mat(temp_pat);
   pat_index=[pat_index temp_pat];
end

a_e=gaus_ex_con_am(:,1:(10000*200));
a_i=gaus_inhib_con_am(:,1:(10000*200));

clear gaus_ex_con_am gaus_inhib_con_am

ds_a_e=[];
for i=1:9
temp=a_e(i,:);
ds_a_e(i,:)=downsample(temp,(10000/100));
end;
ds_a_i=[];
for i=1:4
temp=a_i(i,:);
ds_a_i(i,:)=downsample(temp,(10000/100));
end;

clear a_e a_i

data_temp=vertcat(ds_a_e,ds_a_i);
data=vertcat(data, data_temp);
ei_temp=ones(13,1);
ei_temp(1:9)=0;
ei_temp(10:13)=1;
ei=vertcat(ei, ei_temp);
loc_temp=ones(13,1);
loc_temp(:)=3;
loc=vertcat(loc, loc_temp);
pat=pat_index;


