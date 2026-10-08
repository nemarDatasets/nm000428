length_raster = cellfun('length',db.Raster);
max_length_raster = max(length_raster);
for i = 1:length(db.Raster)
db.Raster{i}(length(db.Raster{i})+1:max_length_raster)=0;
end


%% Raster plot 
%inhib = [18, 20, 23, 24, 25,31,33,37, 38, 39 41,42,43, 44, 47, 58, 60, 61, 62, 63, 77,79, 82, 88, 92, 95, 100, 102:105, 108, 113];
%contralateral_units = [19, 17, 18, 40, 41, 42, 43, 55, 56 ];
%p=[17, 24, 40, 62, 67, 93];
%k= 0;
 %ind = [93:113, 67:92, 24:39, 17:23, 5:16, 1:4, 62:66, 40, 47, 57:61,41:43 ,44: 46, 48:51, 52:56 ];
figure
hold on;
k=0;
for i = 203:207
   
   
    k= k+1;
    %inhib_index = find(inhib==i);
    % contralateral_index = find(contralateral_units ==i);
    if (db.long_unit{i}==0) %&& (isempty(contralateral_index)) % Do not show long units or controlateral units
        v_Raster = db.Raster{i};
        for j = 1: max_length_raster
            Raster_LVF{i}(j) = v_Raster(j);
            if  Raster_LVF{i}(j)==1
                x(1:2)=j - db.T_LVF{i}(1)* 10000;
                y(1:2)=[(k+2-.25) (k+2+.25)];
                if db.SOZ_code{i}==1
                plot(x,y,'green', 'linewidth',.5);
                else 
                plot(x,y,'black', 'linewidth',.5);  
%                 
             end    
            end
            
        end 
%             if db.SOZ_code{i}==1
%                 plot(x,y,'green', 'linewidth',.5); % SOZ units show is green
%                 
%                 
%             else
%                 plot(x,y,'black', 'linewidth',.5);  % neither inhibitory nor SOZ units show in black
%                 
%             end

        end
        if j == db.T_LVF{i}(2) * 10000
            x(1:2)=j - db.T_LVF{i}(1)* 10000;
            y(1:2)=[(k+2-.25) (k+2+.25)];
            plot(x,y,'cyan', 'linewidth',1); % end of LVF shows in cyan
        end
        
        
    end
    

xlabel('Time [100 \mu sec]', 'fontsize', 18);
xlim ([-1.8 * 1000000, 0.7 * 1000000]);
set(gca,'fontsize',16)
ylabel('Unit number');