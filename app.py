import requests
from shiny import App, ui, render, reactive
import matplotlib.pyplot as plt
import pandas as pd
import os

# UI
app_ui = ui.output_plot('module_attendance')

# Server
def server(input,output,session):
    @reactive.Calc
    def prepare_attendance():
        path = os.path.join(os.path.dirname(__file__), "attendance_anonymised.csv")
        df = pd.read_csv(path)

        df = df.rename(columns={
            "Person Code":"Person Code",
            "Unit Instance Code":"Module Code",
            "Calocc Code":"Year",
            "Surname":"Surname",
            "Forename":"Forename",
            "Long Description":"Module Name",
            "Register Event ID":"Event ID",
            "Object ID":"Object ID",
            "Register Event Slot ID":"Event Slot ID",
            "Planned Start Date":"Date",
            "is Positive":"Has Attended",
            "Postive Marks":"Attended",
            "Negative Marks":"NotAttended",
            "Usage Code":"Attendance Code",})
        df["Date"] = pd.to_datetime(df["Date"])

        # Select module and its data
        module_choice = 'History'
        module_data = df[df['Module Name'] == module_choice].copy()

        # Prepare a two column dataframe for groupby function
        attendance_by_date = module_data[['Date','Attended']].copy()
        attendance_by_date.sort_values('Date',inplace=True)
        attendance_by_date.reset_index(drop=True,inplace=True)

        # Find the mean attendence for each day of history class
        daily_attendances = attendance_by_date.groupby('Date').mean()
        daily_attendances.reset_index(inplace=True)

        # Find the average overall attendance
        mean_attendance = attendance_by_date['Attended'].mean()

        return module_choice, daily_attendances, mean_attendance


    @output
    @render.plot
    def module_attendance():
        module_choice, daily_attendances, mean_attendance = prepare_attendance()

        # Display
        fig, ax = plt.subplots()
        fig.autofmt_xdate() # Stops dates from overlapping
        ax.set_ylim(0,105)
        ax.set_title('Attendance in Each ' + module_choice + ' Class')
        ax.set_xlabel('Date (YYYY-MM)')
        ax.set_ylabel('Attendance %')
        ax.plot(daily_attendances['Date'],daily_attendances['Attended']*100)
        ax.axhline(
            y=mean_attendance*100,
            color='red',
            linestyle='--'
        )

        return fig


app = App(app_ui,server)