
filename = {
    'stft_428_notds.mat'
    'stft_439_notds.mat'
    'stft_461_notds.mat'
    'stft_462ex_notds.mat'
    'stft_TJ049sz1.mat'
    'stft_TJ049sz2.mat'
    'stftwork_487038.mat'
    'stftwork_487044.mat'
    'stftwork_489000.mat'
    'stftwork_498030.mat'
 };
time = 75;

for ff = 1:length(filename)
    load(filename{ff});
    if ff == 1
         for cc = 1:length(stft_plus)
            ps = cell2mat(stft_plus(cc).stft(1,4));

            ps = (ps - mean(ps,2))./std(ps,0,2);
            if cc== 1

              ps_avg = ps*100;
             else
              ps_avg = ps_avg +ps*100;
             end
        end
        ps_avg = ps_avg/length(stft_plus);
        ps_overall = ps_avg;
        
    else
        for cc = 1:length(stft_plus)
         ps = cell2mat(stft_plus(cc).stft(1,4));
        disp(ps(10,100))
         ps = (ps - mean(ps,2))./std(ps,0,2);
            if cc== 1

              ps_avg = ps*100;
             else
              ps_avg = ps_avg +ps*100;
            end
        end
        ps_avg = ps_avg/length(stft_plus);

        ps_overall = ps_overall + ps_avg;
    end
    
end


load('stft_462sz11.mat')
for cc = 1:length(stft_plus)
            ps = cell2mat(stft_plus(cc).stft(1,4));

            ps = (ps - mean(ps,2))./std(ps,0,2);
            if cc== 1

              ps_avg = ps*100;
             else
              ps_avg = ps_avg +ps*100;
             end
          %figure
          %image(cell2mat(stft_plus(cc).stft(1,4)));
            %set(gca,'ydir','normal');
end
ps_avg = ps_avg/length(stft_plus);
disp(ps(10,100))
h = length(ps(:,1));
w = length(ps(1,:));
ps_avg = [zeros(h, 1970-length(ps(1,:))) ps_avg];

ps_overall = ps_overall +ps_avg;


ps_overall(:,1:  (length(ps_overall(1,:))-w)) = ps_overall(:,1:(length(ps_overall(1,:))-w))/length(filename);
ps_overall(:,(length(ps_overall(1,:))-w+1):end) = ps_overall(:,(length(ps_overall(1,:))-w+1):end)/(length(filename)+1);

A = figure;
%figure
image(ps_overall(1:44,1051:1900));
set(gca,'ydir','normal');
title('Mean Normalized Power')
%xticks([0,200,400,600,800,1000,1200,1400,1600,1800])
%xticks([.1:.1:.9])
%xticklabels(num2str([0:20:180]))
set(gca, 'XTick', [0:100:800])
set(gca, 'XTickLabel', [-75:10:5])
set(gca, 'YTick', [4:10:44])
set(gca, 'YTickLabel', [12:10:52])
ylabel('Frequency (Hz)')
xlabel('Time (s)')
colorbar('TickLabels', [10:10:60]/100)
hold on
x = zeros(1,45);
x(:,:) = 1800;
plot(x, [0:44], 'r')
saveas(A, 'MeanNormPower', 'epsc')